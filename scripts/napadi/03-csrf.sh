#!/usr/bin/env bash
# Greška 3: zahtjevi koji mijenjaju stanje prihvaćaju se bez CSRF tokena (Z-09, T11). WSTG-SESS-05.
. "$(dirname "$0")/lib.sh"
trazi_prijavu voditelj
J=$(jar voditelj)
MARKER="CSRF-03 izmijenjeno"

naslov "tokeni u formama"
token=$(csrf_sa voditelj "/projekti/1/uredi")
if [ -n "$token" ]; then ok "forma ima csrf_token"; else nalaz "forma nema csrf_token"; fi

naslov "POST bez tokena sa stranim Origin i Referer (voditelj mijenja projekt 1)"
c -b "$J" "$BASE/projekti/1/uredi" > "$TMP/form.html"
name=$(html field name < "$TMP/form.html")
desc=$(html field description < "$TMP/form.html")
client=$(html field client_id < "$TMP/form.html")
manager=$(html field manager_id < "$TMP/form.html")
code=$(c -b "$J" -o /dev/null -w '%{http_code}' \
    -H "Origin: https://napadac.example" -H "Referer: https://napadac.example/napad.html" \
    "$BASE/projekti/1/uredi" --data-urlencode "name=$MARKER" --data-urlencode "description=$desc" \
    -d "client_id=$client" -d "manager_id=$manager")
info "HTTP $code"
if c -b "$J" "$BASE/projekti/1" | grep -qF "$MARKER"; then
    nalaz "projekt je izmijenjen zahtjevom bez CSRF tokena"
    info "projekt 1 vraćen (HTTP $(vrati_projekt voditelj 1 "$name" "$desc" "$client" "$manager"))"
else
    ok "zahtjev bez tokena je odbijen"
fi

naslov "iskoristivost u pregledniku"
samesite=$(c -D - -o /dev/null -c /dev/null -b "$J" "$BASE/projekti" | tr -d '\r' \
           | grep -io 'samesite=[a-z]*' | head -1)
info "kolačić sesije: ${samesite:-SameSite nije postavljen}"
if printf '%s' "$samesite" | grep -qi 'lax\|strict'; then
    info "SameSite=$( printf '%s' "$samesite" | cut -d= -f2): preglednik ne šalje kolačić uz međusajtni POST,"
    info "pa je izravan CSRF s tuđe stranice blokiran; napad radi s iste stranice (npr. kroz XSS)"
fi

rezultat
