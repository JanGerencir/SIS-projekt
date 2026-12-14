#!/usr/bin/env bash
# Greška 5: zadani račun admin s lozinkom u kodu i MD5 hashevi (Z-01, Z-02, T03, T22).
# WSTG-ATHN-02 (zadane vjerodajnice), WSTG-CRYP-04 (slab hash).
. "$(dirname "$0")/lib.sh"

naslov "prijava zadanim računom admin / TechNova2024!"
if prijava admin 'TechNova2024!'; then
    nalaz "prijava zadanim administratorskim računom uspjela"
else
    ok "zadani račun ne postoji ili lozinka ne vrijedi"
fi

naslov "zadane lozinke u kodu"
if grep -rnE '[A-Za-z_]*(PASSWORD|password) = "[^"]{6,}"' app/ --include=*.py | grep -v APP_DB_PASSWORD > "$TMP/kod.txt"; then
    nalaz "lozinka zapisana u kodu:"
    sed 's/^/       /' "$TMP/kod.txt"
else
    ok "nema lozinki zapisanih u kodu"
fi

naslov "algoritam hashiranja lozinki u bazi"
dc exec -T db psql -tA -U portal_admin -d portal -F' ' -c \
  "SELECT CASE WHEN password_hash ~ '^scrypt:' THEN split_part(password_hash, '\$', 1)
               WHEN password_hash ~ '^[0-9a-f]{32}\$' THEN 'MD5 (32 hex, bez soli)'
               ELSE 'drugo' END AS algoritam, count(*) FROM users GROUP BY 1" > "$TMP/hash.txt"
sed 's/^/   /' "$TMP/hash.txt"
if grep -q 'MD5\|drugo' "$TMP/hash.txt"; then
    nalaz "lozinke nisu hashirane scryptom"
elif [ -s "$TMP/hash.txt" ]; then
    ok "sve lozinke su scrypt hashevi"
fi

rezultat
