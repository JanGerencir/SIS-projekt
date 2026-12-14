"""Pravila nadzora: Z-18."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "monitor"))
import monitor  # noqa: E402

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


def ev(event, seconds=0, ip="192.0.2.1", user=None):
    return {"ts": (T0 + timedelta(seconds=seconds)).isoformat(), "event": event,
            "outcome": "x", "ip": ip, "user": user, "path": "/"}


def run(events):
    d = monitor.Detector()
    return [a for e in events for a in d.process(e)]


def test_pravilo_a_pet_neuspjelih_prijava_u_minuti():
    alerts = run([ev("login_failed", i * 10) for i in range(5)])
    assert [a["rule"] for a in alerts] == ["a"]


def test_pravilo_a_ne_okida_kad_su_prijave_razmaknute():
    assert run([ev("login_failed", i * 20) for i in range(5)]) == []


def test_pravilo_a_po_ip_adresi():
    events = [ev("login_failed", i, ip=f"192.0.2.{i}") for i in range(10)]
    assert run(events) == []


def test_pravilo_b_deset_odbijenih_pristupa_u_5_minuta():
    alerts = run([ev("access_denied", i * 25, user="klijent1") for i in range(10)])
    assert [a["rule"] for a in alerts] == ["b"] and alerts[0]["user"] == "klijent1"


def test_pravilo_b_devet_nije_dovoljno():
    assert run([ev("access_denied", i, user="klijent1") for i in range(9)]) == []


def test_pravilo_c_svaki_odbijeni_upload():
    alerts = run([ev("upload_rejected", 0, ip="192.0.2.9")])
    assert [a["rule"] for a in alerts] == ["c"]


def test_isti_alarm_se_ne_ponavlja_5_minuta():
    events = [ev("login_failed", i) for i in range(20)]               # 20 u 20 sekundi
    events += [ev("login_failed", 301 + i) for i in range(5)]         # nakon 5 minuta
    assert [a["rule"] for a in run(events)] == ["a", "a"]


def test_pratitelj_logova_nakon_rotacije(tmp_path):
    log = tmp_path / "security.log"
    log.write_text("")
    f = monitor.LogFollower(str(log), from_start=True)
    with open(log, "a") as out:
        out.write(json.dumps(ev("login_failed")) + "\n")
    assert len(f.read_lines()) == 1
    os.rename(log, tmp_path / "security.log.1")                        # rotacija
    log.write_text(json.dumps(ev("upload_rejected")) + "\n")
    lines = f.read_lines()
    assert [json.loads(line)["event"] for line in lines] == ["upload_rejected"]


def test_alarm_se_zapisuje_u_datoteku_i_na_stdout(tmp_path, capsys):
    out = tmp_path / "alerts.log"
    [alert] = run([ev("upload_rejected", 0, ip="192.0.2.9")])
    monitor.emit(alert, str(out))
    assert json.loads(out.read_text())["rule"] == "c"
    assert capsys.readouterr().out.startswith("ALARM ")


def test_heartbeat_za_healthcheck(tmp_path, monkeypatch):
    beat = tmp_path / "hb"
    monkeypatch.setattr(monitor, "HEARTBEAT_FILE", str(beat))
    monitor.heartbeat()
    assert beat.read_text().endswith("+00:00")


def test_neispravno_vrijeme_dogadaja_ne_rusi_nadzor():
    assert monitor.parse_ts("nije-vrijeme").tzinfo is not None
    assert monitor.parse_ts("2026-01-01T12:00:00").tzinfo is not None


def test_pratitelj_ceka_datoteku_i_nedovrsen_redak(tmp_path):
    log = tmp_path / "security.log"
    f = monitor.LogFollower(str(log))
    assert f.read_lines() == []                                       # datoteka još ne postoji
    log.write_text("")
    assert f.read_lines() == []
    with open(log, "a") as out:
        out.write('{"event": "login_')                                  # nedovršen redak
    assert f.read_lines() == []
    with open(log, "a") as out:
        out.write('failed"}\n')
    assert f.read_lines() == ['{"event": "login_failed"}']
