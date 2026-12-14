#!/usr/bin/env bash
# Okida 3 pravila nadzora (Z-18) i sprema alerts.log i pripadne sigurnosne događaje.
# Pokreće se nad svježim portalom (docker compose down -v, up, flask seed), da alerts.log
# sadrži samo ove alarme.
#   scripts/skeniranje/nadzor.sh v1
NAPADI_COOKIES=$(mktemp -d); export NAPADI_COOKIES
. "$(dirname "$0")/../napadi/lib.sh"
trap 'rm -rf "$NAPADI_COOKIES"' EXIT
OUT=reports/${1:?navedi verziju, npr. v1}/nadzor
mkdir -p "$OUT"
start=$(dc exec -T app sh -c 'cat /var/log/portal/security.log 2>/dev/null | wc -l' | tr -d ' ')

naslov "pravilo a: 6 neuspjelih prijava s iste IP adrese unutar 1 minute"
for i in 1 2 3 4 5 6; do
    rm -f "$(jar napadac$i)"
    prijava "napadac$i" "kriva-lozinka-$i" && info "prijava $i uspjela?!" || info "prijava $i odbijena"
done
ocisti_blokade

naslov "pravilo b: klijent1 11 puta otvara administraciju"
trazi_prijavu klijent1
for i in $(seq 11); do printf '%s ' "$(c -b "$(jar klijent1)" -o /dev/null -w '%{http_code}' "$BASE/admin/korisnici")"; done
echo

naslov "pravilo c: upload HTML-a umjesto PDF-a"
printf '<html>nadzor</html>' > "$TMP/nadzor.html"
info "HTTP $(c -b "$(jar klijent1)" -o /dev/null -w '%{http_code}' "$BASE/projekti/1/dokumenti" \
    -F "csrf_token=$(csrf_sa klijent1 /projekti/1)" -F "file=@$TMP/nadzor.html;filename=nadzor.html;type=text/html")"
trazi_prijavu voditelj
obrisi_dokumente voditelj 1 "nadzor.html"

sleep 4
dc exec -T monitor cat /var/log/alerts/alerts.log > "$OUT/alerts.log" 2>/dev/null || : > "$OUT/alerts.log"
dc exec -T app sh -c "tail -n +$((start + 1)) /var/log/portal/security.log" > "$OUT/security-dogadaji.log"
dc logs monitor --no-log-prefix > "$OUT/monitor-stdout.log" 2>&1

naslov "alarmi"
python3 - "$OUT" <<'PY'
import collections, json, sys
out = sys.argv[1]
alerts = [json.loads(l) for l in open(f"{out}/alerts.log", encoding="utf-8") if l.strip()]
events = collections.Counter(json.loads(l)["event"] for l in open(f"{out}/security-dogadaji.log", encoding="utf-8") if l.strip())
fired = {a["rule"] for a in alerts}
rows = [("a", "5+ login_failed s iste IP adrese u 1 min", "login_failed"),
        ("b", "10+ access_denied istog korisnika u 5 min", "access_denied"),
        ("c", "svaki upload_rejected", "upload_rejected")]
lines = ["| Pravilo | Uvjet | Događaja u logu | Alarm |", "|---|---|---|---|"]
for rule, cond, ev in rows:
    if rule in fired:
        status = "okinut"
    elif events[ev] == 0:
        status = "**nadzor ne vidi** (aplikacija ne bilježi događaj)"
    else:
        status = "**nije okinut**"
    lines.append(f"| {rule} | {cond} | {ev}: {events[ev]} | {status} |")
open(f"{out}/nadzor.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
PY
