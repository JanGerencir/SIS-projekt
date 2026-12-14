#!/usr/bin/env bash
# ZAP nad lokalnim portalom (docker compose), izvještaji u reports/VERZIJA/zap/.
#   scripts/skeniranje/zap.sh v1 [baseline|a|b|sve]
#
#   baseline  pasivni scan bez prijave (isto kao u pipelineu)
#   a         aktivni scan bez prijave: forma /prijava i javni dio
#   b         aktivni scan prijavljen kao administrator (zapadmin), cijeli portal
#
# Limiti portala i kako se poštuju:
#   nginx   20 zahtjeva/s (burst 40) općenito i 30/min (burst 10) za POST /prijava;
#           ZAP radi s 1 threadom i pauzom između zahtjeva: 2100 ms u scanu A (< 0,5/s)
#           i 70 ms u scanu B (< 15/s). Spider radi s 1 threadom.
#   blokada prijave (5 neuspjelih u 15 min): tijekom scana A pomoćna petlja svake 2 s
#           briše tablicu login_attempts, da payloadi stignu do provjere lozinke.
#           Aplikacija se ne mijenja; broj odbijenih (429) zapisuje se u statistika.md.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 2
VERZIJA=${1:?navedi verziju, npr. v1}
KORAK=${2:-sve}
OUT=reports/$VERZIJA/zap
mkdir -p "$OUT"
chmod 777 "$OUT"
eval "$(grep -E '^  ZAP_IMAGE:' .github/workflows/security.yml | sed -E 's/^  ([A-Z_]+): (.*)$/\1=\2/')"
NET=sis-projekt_frontend
TARGET=https://nginx
ZAP=sis-zap
KEY=$(python3 -c "import secrets; print(secrets.token_hex(16))")
MAX_MIN_A=${MAX_MIN_A:-60}
MAX_MIN_B=${MAX_MIN_B:-90}

NAPADI_COOKIES=$(mktemp -d); export NAPADI_COOKIES
. scripts/napadi/lib.sh
cd "$ROOT" || exit 2
trap 'docker rm -f "$ZAP" >/dev/null 2>&1; kill $(jobs -p) 2>/dev/null; rm -rf "$NAPADI_COOKIES"' EXIT

STAT="$OUT/statistika.md"
[ -f "$STAT" ] || {
    echo "| Scan | Trajanje (min) | Zahtjeva (ZAP) | Odgovora nginxa | 429 limit nginxa | 429 blokada prijave | Napomena |"
    echo "|---|---|---|---|---|---|---|"
} > "$STAT"

zapi() {   # zapi PUTANJA [param=vrijednost ...]
    local path=$1; shift
    local args=(--data-urlencode "apikey=$KEY")
    for p in "$@"; do args+=(--data-urlencode "$p"); done
    docker exec "$ZAP" curl -s -G "http://127.0.0.1:8090$path" "${args[@]}"
}
jget() { python3 -c "import json,sys; print(json.load(sys.stdin)$1)"; }

sec_log_lines() { dc exec -T app sh -c 'cat /var/log/portal/security.log 2>/dev/null | wc -l' | tr -d ' '; }
blocked_since() {   # broj login_blocked događaja nakon retka N
    dc exec -T app sh -c "tail -n +$(( $1 + 1 )) /var/log/portal/security.log" | grep -c '"event": "login_blocked"'
}
nginx_stats() {     # "ukupno 429_ukupno 429_nginx" od trenutka SINCE
    dc logs nginx --since "$1" --no-log-prefix 2>&1 | python3 -c '
import re, sys
total = s429 = limit = 0
for line in sys.stdin:
    if "limiting requests" in line and "delaying" not in line:
        limit += 1
    m = re.search(r"\" (\d{3}) \d+ ", line)
    if m:
        total += 1
        s429 += m.group(1) == "429"
print(total, s429, limit)'
}

start_zap() {
    docker rm -f "$ZAP" >/dev/null 2>&1
    docker run -d --name "$ZAP" --network "$NET" -v "$ROOT/$OUT:/zap/wrk:rw" "$ZAP_IMAGE" \
        zap.sh -daemon -host 127.0.0.1 -port 8090 -config api.key="$KEY" \
        -config connection.timeoutInSecs=60 >/dev/null
    for _ in $(seq 90); do
        zapi /JSON/core/view/version/ 2>/dev/null | grep -q version && return 0
        sleep 2
    done
    echo "ZAP se nije pokrenuo"; exit 2
}

wait_for() {   # wait_for spider|ascan ID
    while true; do
        st=$(zapi "/JSON/$1/view/status/" "scanId=$2" | jget "['status']")
        printf '\r   %s: %s%%   ' "$1" "$st"
        [ "$st" = "100" ] && break
        sleep 10
    done
    echo
}

report() {   # report IME NASLOV
    for t in traditional-json traditional-html traditional-md; do
        ext=${t#traditional-}
        zapi /JSON/reports/action/generate/ "title=$2" "template=$t" "reportDir=/zap/wrk" \
             "reportFileName=$1.$ext" "sites=$TARGET" >/dev/null
    done
    python3 scripts/ci/gate.py zap "$OUT/$1.json" | head -1
}

stat_row() {   # stat_row NAZIV POCETAK_EPOCH SINCE LOG_LINES NAPOMENA
    local trajanje msgs n
    trajanje=$(( ($(date +%s) - $2 + 30) / 60 ))
    msgs=$(zapi /JSON/core/view/numberOfMessages/ "baseurl=$TARGET" | jget "['numberOfMessages']")
    read -r n_total n429 nlimit <<< "$(nginx_stats "$3")"
    n=$(blocked_since "$4")
    echo "| $1 | $trajanje | $msgs | $n_total | $nlimit | $n | $5 |" >> "$STAT"
    echo "   zahtjeva $msgs, nginx odgovora $n_total, 429 ukupno $n429 (limit nginxa $nlimit, blokada prijave $n)"
}

# ---------------------------------------------------------------------------------------
if [ "$KORAK" = baseline ] || [ "$KORAK" = sve ]; then
    naslov "ZAP baseline (bez prijave, pasivno)"
    since=$(date -u +%Y-%m-%dT%H:%M:%SZ); t0=$(date +%s); lines=$(sec_log_lines)
    docker run --rm --network "$NET" -v "$ROOT/$OUT:/zap/wrk:rw" "$ZAP_IMAGE" \
        zap-baseline.py -t "$TARGET/" -I -J zap-baseline.json -r zap-baseline.html \
        -w zap-baseline.md > "$OUT/zap-baseline.txt" 2>&1
    python3 scripts/ci/gate.py zap "$OUT/zap-baseline.json" | head -1
    read -r n_total n429 nlimit <<< "$(nginx_stats "$since")"
    echo "| baseline | $(( ($(date +%s) - t0 + 30) / 60 )) | – | $n_total | $nlimit | $(blocked_since "$lines") | pasivni scan, spider 1 min |" >> "$STAT"
fi

# ---------------------------------------------------------------------------------------
if [ "$KORAK" = a ] || [ "$KORAK" = sve ]; then
    naslov "ZAP aktivni scan A: bez prijave, forma /prijava (najviše $MAX_MIN_A min)"
    start_zap
    zapi /JSON/ascan/action/setOptionThreadPerHost/ "Integer=1" >/dev/null
    zapi /JSON/ascan/action/setOptionDelayInMs/ "Integer=2100" >/dev/null
    zapi /JSON/spider/action/setOptionThreadCount/ "Integer=1" >/dev/null
    zapi /JSON/ascan/action/setOptionMaxScanDurationInMins/ "Integer=$MAX_MIN_A" >/dev/null
    since=$(date -u +%Y-%m-%dT%H:%M:%SZ); t0=$(date +%s); lines=$(sec_log_lines)
    ( while true; do ocisti_blokade; sleep 2; done ) &
    CLEANER=$!
    id=$(zapi /JSON/spider/action/scan/ "url=$TARGET/prijava" "maxChildren=10" "recurse=true" | jget "['scan']")
    wait_for spider "$id"
    id=$(zapi /JSON/ascan/action/scan/ "url=$TARGET/" "recurse=true" "inScopeOnly=false" | jget "['scan']")
    wait_for ascan "$id"
    kill "$CLEANER" 2>/dev/null
    report zap-aktivni-a "ZAP aktivni scan A (bez prijave) - $VERZIJA"
    stat_row "aktivni A (bez prijave)" "$t0" "$since" "$lines" "1 thread, 2100 ms između zahtjeva, login_attempts se briše svake 2 s"
fi

# ---------------------------------------------------------------------------------------
if [ "$KORAK" = b ] || [ "$KORAK" = sve ]; then
    naslov "ZAP aktivni scan B: prijavljen kao zapadmin (najviše $MAX_MIN_B min)"
    ZAP_PASS=$(python3 -c "import secrets; print('Zap-' + secrets.token_urlsafe(18))")
    dc exec -T db psql -q -U portal_admin -d portal -c "DELETE FROM users WHERE username='zapadmin'" >/dev/null 2>&1
    printf '%s\n%s\n' "$ZAP_PASS" "$ZAP_PASS" | dc exec -T app flask create-admin --username zapadmin >/dev/null 2>&1
    ADMIN_ID=$(dc exec -T db psql -tA -U portal_admin -d portal -c "SELECT id FROM users WHERE username='zapadmin'")
    prijava zapadmin "$ZAP_PASS" || { echo "prijava zapadmin nije uspjela"; exit 2; }
    cookie() { awk '$6 == "session" {print $7}' "$(jar zapadmin)" | tail -1; }

    start_zap
    zapi /JSON/ascan/action/setOptionThreadPerHost/ "Integer=1" >/dev/null
    zapi /JSON/ascan/action/setOptionDelayInMs/ "Integer=70" >/dev/null
    zapi /JSON/spider/action/setOptionThreadCount/ "Integer=1" >/dev/null
    zapi /JSON/ascan/action/setOptionMaxScanDurationInMins/ "Integer=$MAX_MIN_B" >/dev/null
    zapi /JSON/spider/action/setOptionMaxDuration/ "Integer=5" >/dev/null
    for rx in ".*/odjava.*" ".*/obrisi$" ".*/admin/korisnici/$ADMIN_ID/uredi.*" ".*/prijava.*"; do
        zapi /JSON/spider/action/excludeFromScan/ "regex=$rx" >/dev/null
        zapi /JSON/ascan/action/excludeFromScan/ "regex=$rx" >/dev/null
    done
    set_cookie() {
        zapi /JSON/replacer/action/removeRule/ "description=sesija" >/dev/null
        zapi /JSON/replacer/action/addRule/ "description=sesija" "enabled=true" \
             "matchType=REQ_HEADER" "matchRegex=false" "matchString=Cookie" \
             "replacement=session=$(cookie)" >/dev/null
    }
    set_cookie
    # sesija vrijedi 30 min, pa se svakih 15 min izdaje nova prijava i novi kolačić
    ( while sleep 900; do rm -f "$(jar zapadmin)"; prijava zapadmin "$ZAP_PASS" && set_cookie; done ) &
    RELOGIN=$!
    since=$(date -u +%Y-%m-%dT%H:%M:%SZ); t0=$(date +%s); lines=$(sec_log_lines)
    id=$(zapi /JSON/spider/action/scan/ "url=$TARGET/projekti" "recurse=true" | jget "['scan']")
    wait_for spider "$id"
    zapi /JSON/core/view/urls/ "baseurl=$TARGET" | python3 -c "import json,sys; [print(u) for u in json.load(sys.stdin)['urls']]" > "$OUT/zap-aktivni-b-urls.txt"
    echo "   spider: $(wc -l < "$OUT/zap-aktivni-b-urls.txt" | tr -d ' ') URL-ova"
    id=$(zapi /JSON/ascan/action/scan/ "url=$TARGET/" "recurse=true" "inScopeOnly=false" | jget "['scan']")
    wait_for ascan "$id"
    kill "$RELOGIN" 2>/dev/null
    if c -H "Cookie: session=$(cookie)" -o /dev/null -w '%{http_code}' "$BASE/projekti" | grep -q 200; then
        prijavljen_na_kraju="sesija vrijedila do kraja"
    else
        prijavljen_na_kraju="SESIJA ISTEKLA tijekom scana"
    fi
    report zap-aktivni-b "ZAP aktivni scan B (prijavljen kao administrator) - $VERZIJA"
    stat_row "aktivni B (administrator)" "$t0" "$since" "$lines" "1 thread, 70 ms između zahtjeva; $prijavljen_na_kraju"
fi
exit 0
