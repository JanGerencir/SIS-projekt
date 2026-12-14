#!/usr/bin/env bash
# Greška 4: nesiguran upload (Z-11, T18, T25). WSTG-BUSL-08, WSTG-BUSL-09, WSTG-ATHZ-01.
. "$(dirname "$0")/lib.sh"
trazi_prijavu klijent1
trazi_prijavu voditelj
J=$(jar klijent1)
printf '<html><body><p id="napad-04">lazna stranica</p></body></html>' > "$TMP/napad-04.html"
printf '%%PDF-1.4\n%% napad-04\n%%%%EOF\n' > "$TMP/napad-04-ok.pdf"

upload() {   # upload DATOTEKA IME TIP -> HTTP kod
    local token
    token=$(csrf_sa klijent1 "/projekti/1")
    c -b "$J" -c "$J" -o /dev/null -w '%{http_code}' "$BASE/projekti/1/dokumenti" \
        -F "csrf_token=$token" -F "file=@$1;filename=$2;type=$3"
}

naslov "kontrola: ispravan PDF (mora proći, inače napad nije izveden)"
code=$(upload "$TMP/napad-04-ok.pdf" "napad-04-kontrola.pdf" "application/pdf")
info "HTTP $code"
if [ "$code" != "302" ]; then
    echo "   Ispravan PDF nije prihvaćen, napad se ne može izvesti."
    rezultat_greska
fi

naslov "HTML umjesto PDF-a (klijent1, svoj projekt 1)"
code=$(upload "$TMP/napad-04.html" "napad-04.html" "text/html")
info "HTTP $code"
if c -b "$J" "$BASE/projekti/1" | grep -qF "napad-04.html"; then
    nalaz "HTML datoteka je prihvaćena"
else
    ok "HTML datoteka je odbijena"
fi

naslov "HTML s ekstenzijom .pdf i tipom application/pdf (bez potpisa %PDF-)"
code=$(upload "$TMP/napad-04.html" "napad-04-lazni.pdf" "application/pdf")
info "HTTP $code"
if c -b "$J" "$BASE/projekti/1" | grep -qF "napad-04-lazni.pdf"; then
    nalaz "datoteka bez potpisa %PDF- je prihvaćena"
else
    ok "datoteka bez potpisa %PDF- je odbijena"
fi

naslov "izravan pristup učitanoj datoteci bez prijave (web root)"
for path in /static/uploads/napad-04.html /static/uploads/napad-04-lazni.pdf; do
    code=$(curl -sk -o "$TMP/izravno" -w '%{http_code}' "$BASE$path")
    if [ "$code" = "200" ] && grep -qF 'napad-04' "$TMP/izravno"; then
        nalaz "GET $path bez prijave: 200"
    else
        ok "GET $path bez prijave: $code"
    fi
done

naslov "path traversal u imenu datoteke"
code=$(upload "$TMP/napad-04-ok.pdf" "../../../../tmp/napad-04.pdf" "application/pdf")
info "HTTP $code"
if dc exec -T app test -f /tmp/napad-04.pdf 2>/dev/null; then
    nalaz "datoteka je zapisana izvan direktorija za upload: /tmp/napad-04.pdf"
else
    ok "ime iz zahtjeva ne određuje putanju na disku"
fi
stored=$(dc exec -T db psql -tA -U portal_admin -d portal \
         -c "SELECT stored_name FROM documents ORDER BY id DESC LIMIT 1" 2>/dev/null)
info "ime zadnje datoteke na disku: $stored"

naslov "čišćenje"
obrisi_dokumente voditelj 1 "napad-04"
dc exec -T app rm -f /tmp/napad-04.pdf 2>/dev/null
info "dokumenti napad-04 obrisani"

rezultat
