#!/usr/bin/env bash
# Testovi u headless pregledniku (Chromium) nad lokalnim portalom; rezultat u reports/VERZIJA/rucni/.
#   scripts/skeniranje/preglednik.sh v1
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT"
OUT=reports/${1:?navedi verziju, npr. v1}/rucni
mkdir -p "$OUT"
chmod 777 "$OUT"
set -a; . ./.env; set +a
docker build -q -t sis-projekt-preglednik:local tests/preglednik >/dev/null
docker run --rm --network sis-projekt_frontend --network-alias napadac \
  -e SEED_VODITELJ_PASSWORD -e SEED_KLIJENT1_PASSWORD \
  -v "$ROOT/scripts/skeniranje/preglednik.py:/work/preglednik.py:ro" -v "$ROOT/$OUT:/out" \
  sis-projekt-preglednik:local python3 preglednik.py /out | tee "$OUT/preglednik.md"
