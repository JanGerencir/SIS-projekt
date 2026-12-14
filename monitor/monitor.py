"""Nadzor sigurnosnih događaja portala (Z-18).

Prati security.log (i nakon rotacije), događaje drži u kliznim vremenskim prozorima
i zapisuje alarme u alerts.log i na stdout. Radi bez mreže, logove čita samo za čitanje.

Pravila:
  a  5 ili više login_failed s iste IP adrese u 1 minuti            (T01)
  b  10 ili više access_denied istog korisnika u 5 minuta           (T13, T16)
  c  svaki upload_rejected                                         (T18)
Isti alarm za istu IP adresu ili korisnika ne ponavlja se 5 minuta (T20).
"""
import json
import os
import sys
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

LOG_FILE = os.environ.get("SECURITY_LOG", "/var/log/portal/security.log")
ALERT_FILE = os.environ.get("ALERT_LOG", "/var/log/alerts/alerts.log")
# privatni tmpfs kontejnera nadzora (read_only korijen), nije dijeljeni /tmp
HEARTBEAT_FILE = os.environ.get("HEARTBEAT_FILE", "/tmp/monitor.heartbeat")  # nosec B108
POLL_SECONDS = 1.0
COOLDOWN = timedelta(minutes=5)

RULES = {
    "a": {"event": "login_failed", "key": "ip", "threshold": 5,
          "window": timedelta(minutes=1),
          "opis": "5 ili više neuspjelih prijava s iste IP adrese u 1 minuti"},
    "b": {"event": "access_denied", "key": "user", "threshold": 10,
          "window": timedelta(minutes=5),
          "opis": "10 ili više odbijenih pristupa istog korisnika u 5 minuta"},
    "c": {"event": "upload_rejected", "key": "ip", "threshold": 1,
          "window": timedelta(seconds=0),
          "opis": "pokušaj uploada nedopuštene datoteke"},
}


def parse_ts(value):
    try:
        ts = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return datetime.now(timezone.utc)
    return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)


class Detector:
    """Pravila nad nizom događaja. Vrijeme se uzima iz događaja, ne iz sata."""

    def __init__(self):
        self.windows = defaultdict(deque)           # (pravilo, ključ) -> vremena događaja
        self.last_alert = {}                        # (pravilo, ključ) -> vrijeme alarma

    def process(self, event):
        alerts = []
        ts = parse_ts(event.get("ts"))
        for rule_id, rule in RULES.items():
            if event.get("event") != rule["event"]:
                continue
            key_value = event.get(rule["key"])
            if key_value is None and rule["key"] == "user":
                key_value = f"ip:{event.get('ip')}"
            slot = (rule_id, str(key_value))
            window = self.windows[slot]
            window.append(ts)
            while window and ts - window[0] > rule["window"]:
                window.popleft()
            if len(window) < rule["threshold"]:
                continue
            last = self.last_alert.get(slot)
            if last is not None and ts - last < COOLDOWN:
                continue
            self.last_alert[slot] = ts
            alerts.append({
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "event_ts": ts.isoformat(timespec="seconds"),
                "rule": rule_id,
                "opis": rule["opis"],
                rule["key"]: key_value,
                "count": len(window),
                "path": event.get("path"),
            })
        return alerts


class LogFollower:
    """Čita nove retke iz datoteke i prati rotaciju (promjena inodea ili skraćivanje)."""

    def __init__(self, path, from_start=False):
        self.path = path
        self.handle = None
        self.inode = None
        self.from_start = from_start
        self.buffer = ""

    def _open(self):
        try:
            handle = open(self.path, encoding="utf-8")
        except FileNotFoundError:
            return False
        self.handle = handle
        self.inode = os.fstat(handle.fileno()).st_ino
        if not self.from_start:
            handle.seek(0, os.SEEK_END)
        self.from_start = True                      # nove datoteke nakon rotacije čitaju se od početka
        return True

    def read_lines(self):
        if self.handle is None and not self._open():
            return []
        lines = self._drain()
        try:
            stat = os.stat(self.path)
        except FileNotFoundError:
            return lines
        if stat.st_ino != self.inode or stat.st_size < self.handle.tell():
            lines += self._drain()                  # ostatak stare datoteke
            self.handle.close()
            self.handle = None
            if self._open():
                lines += self._drain()
        return lines

    def _drain(self):
        data = self.handle.read()
        if not data:
            return []
        data = self.buffer + data
        lines = data.split("\n")
        self.buffer = lines.pop()                   # nedovršen redak čeka sljedeće čitanje
        return [line for line in lines if line.strip()]


def emit(alert, alert_file):
    line = json.dumps(alert, ensure_ascii=False)
    print(f"ALARM {line}", flush=True)
    with open(alert_file, "a", encoding="utf-8") as out:
        out.write(line + "\n")


def heartbeat():
    """Oznaka za healthcheck kontejnera: nadzor je živ dok se datoteka redovito osvježava."""
    with open(HEARTBEAT_FILE, "w", encoding="utf-8") as out:
        out.write(datetime.now(timezone.utc).isoformat(timespec="seconds"))


def main():
    from_start = "--from-start" in sys.argv
    follower = LogFollower(LOG_FILE, from_start=from_start)
    detector = Detector()
    print(f"Nadzor pokrenut: {LOG_FILE} -> {ALERT_FILE}", flush=True)
    while True:
        for line in follower.read_lines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            for alert in detector.process(event):
                emit(alert, ALERT_FILE)
        heartbeat()
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
