#!/usr/bin/env bash
# Greška 7: ovisnost s poznatom ranjivošću HIGH/CRITICAL (Z-19, T19).
. "$(dirname "$0")/lib.sh"
TRIVY_IMAGE=aquasec/trivy:0.77.0

naslov "Trivy nad requirements.txt (HIGH, CRITICAL)"
docker run --rm -v trivy-cache:/root/.cache/ -v "$ROOT/requirements.txt:/src/requirements.txt:ro" \
  "$TRIVY_IMAGE" fs --quiet --scanners vuln --severity HIGH,CRITICAL --format json /src > "$TMP/trivy.json" \
  || { echo "   Trivy se nije mogao pokrenuti."; rezultat_greska; }
python3 - "$TMP/trivy.json" > "$TMP/cve.txt" <<'PY'
import json, sys
for r in json.load(open(sys.argv[1])).get("Results") or []:
    for v in r.get("Vulnerabilities") or []:
        print(f'{v["PkgName"]} {v["InstalledVersion"]}: {v["VulnerabilityID"]} '
              f'{v["Severity"]} (popravljeno u {v.get("FixedVersion") or "-"})')
PY
if [ -s "$TMP/cve.txt" ]; then
    while read -r line; do nalaz "$line"; done < "$TMP/cve.txt"
else
    ok "nema ranjivosti HIGH ni CRITICAL"
fi

naslov "verzije u pokrenutom kontejneru"
dc exec -T app python -c "import importlib.metadata as m; print('   Flask', m.version('flask'), '/ Werkzeug', m.version('werkzeug'))"

rezultat
