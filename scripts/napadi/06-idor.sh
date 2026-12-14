#!/usr/bin/env bash
# Greška 6: IDOR, tuđi projekt i dokument promjenom ID-a (Z-10, T13). WSTG-ATHZ-04.
. "$(dirname "$0")/lib.sh"
trazi_prijavu klijent1
trazi_prijavu klijent2
trazi_prijavu voditelj
printf '%%PDF-1.4\n%% Povjerljivi ugovor klijenta 2 (napad-06)\n%%%%EOF\n' > "$TMP/ugovor-06.pdf"

naslov "priprema: klijent2 učitava ugovor u svoj projekt 3"
token=$(csrf_sa klijent2 "/projekti/3")
c -b "$(jar klijent2)" -c "$(jar klijent2)" -o /dev/null -w "   HTTP %{http_code}\n" "$BASE/projekti/3/dokumenti" \
  -F "csrf_token=$token" -F "file=@$TMP/ugovor-06.pdf;filename=ugovor-06.pdf;type=application/pdf"
doc=$(c -b "$(jar klijent2)" "$BASE/projekti/3" | html cells | grep -F 'ugovor-06.pdf' | cut -d'|' -f1 | tail -1)
if [ -z "$doc" ]; then
    echo "   Ugovor se nije mogao učitati."
    rezultat_greska
fi
info "ID dokumenta: $doc"

naslov "klijent1 mijenja ID u URL-u"
for p in 3 4; do
    code=$(c -b "$(jar klijent1)" -o /dev/null -w '%{http_code}' "$BASE/projekti/$p")
    if [ "$code" = "200" ]; then nalaz "GET /projekti/$p (tuđi): 200"; else ok "GET /projekti/$p (tuđi): $code"; fi
done
code=$(c -b "$(jar klijent1)" -o "$TMP/preuzeto" -w '%{http_code}' "$BASE/dokumenti/$doc")
if [ "$code" = "200" ] && grep -qF 'napad-06' "$TMP/preuzeto"; then
    nalaz "GET /dokumenti/$doc (tuđi ugovor): 200, sadržaj preuzet"
else
    ok "GET /dokumenti/$doc (tuđi ugovor): $code"
fi
code=$(c -b "$(jar klijent1)" -o /dev/null -w '%{http_code}' "$BASE/projekti/999999")
info "GET /projekti/999999 (nepostojeći): $code (tuđi i nepostojeći trebaju dati isti kod)"

naslov "čišćenje"
obrisi_dokumente voditelj 3 "ugovor-06.pdf"
info "ugovor obrisan"

rezultat
