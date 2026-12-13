#!/usr/bin/env bash
# Greška 8: SECRET_KEY i lozinka baze u kodu (Z-06, T09, T23).
. "$(dirname "$0")/lib.sh"
GITLEAKS_IMAGE=ghcr.io/gitleaks/gitleaks:v8.30.1

naslov "Gitleaks nad kodom (bez .env)"
docker run --rm -v "$ROOT/app:/src/app:ro" -v "$ROOT/db:/src/db:ro" -v "$ROOT/docker-compose.yml:/src/docker-compose.yml:ro" \
  "$GITLEAKS_IMAGE" dir /src --no-banner --no-color --redact=50 -v 2>&1 \
  | grep -E '^(RuleID|File|Line|Secret):' > "$TMP/gitleaks.txt"
if [ -s "$TMP/gitleaks.txt" ]; then
    nalaz "Gitleaks nalazi tajne:"
    sed 's/^/       /' "$TMP/gitleaks.txt"
else
    ok "Gitleaks ne nalazi tajne u kodu"
fi

naslov "lozinka baze zapisana u kodu"
if grep -rnE 'APP_DB_PASSWORD ?= ?"[^"$]+"' app/ db/ > "$TMP/db.txt"; then
    nalaz "lozinka baze u kodu:"
    sed 's/^/       /' "$TMP/db.txt"
else
    ok "lozinka baze dolazi iz okruženja"
fi

naslov "krivotvorenje sesije ključem iz koda"
KEY=$(grep -rhoE 'SECRET_KEY ?= ?"[0-9a-fA-F]{32,}"' app/ | head -1 | cut -d'"' -f2)
if [ -z "$KEY" ]; then
    ok "u kodu nema SECRET_KEY, krivotvorenje se ne može pokušati"
else
    # kolačić s flash porukom potpisan ključem iz koda: ako ga portal prihvati, ključ je stvarni
    COOKIE=$(docker run --rm --network none -e KEY="$KEY" --entrypoint python sis-projekt-app:local -c '
import os
from flask import Flask
a = Flask("napadac"); a.secret_key = os.environ["KEY"]
print(a.session_interface.get_signing_serializer(a).dumps({"_flashes": [["message", "KRIVOTVORENO-08"]]}))')
    if c -H "Cookie: session=$COOKIE" "$BASE/prijava" | grep -qF "KRIVOTVORENO-08"; then
        nalaz "portal prihvaća kolačić potpisan ključem iz koda (moguće krivotvorenje sesije)"
    else
        ok "ključ iz koda ne odgovara ključu portala"
    fi
fi

rezultat
