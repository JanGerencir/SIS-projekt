#!/usr/bin/env bash
# Greška 2: XSS u opisu projekta i upitu pretrage (Z-08, T17). WSTG-INPV-01, WSTG-INPV-02.
# Odvaja "ranjivost postoji u kodu" (neescapiran izlaz) od "iskoristiva u pregledniku" (CSP).
. "$(dirname "$0")/lib.sh"
trazi_prijavu klijent1
trazi_prijavu voditelj
PAYLOAD_R='<script>alert("xss-02")</script>'
PAYLOAD_S='<img src=x onerror=alert("xss-02")>'

naslov "reflektirani XSS u pretrazi (klijent1)"
if c -b "$(jar klijent1)" -G "$BASE/projekti/pretraga" --data-urlencode "q=$PAYLOAD_R" \
   | grep -qF "$PAYLOAD_R"; then
    nalaz "upit se vraća neescapiran: $PAYLOAD_R"
else
    ok "upit je escapiran"
fi

naslov "pohranjeni XSS u opisu projekta 1 (unosi voditelj, gleda klijent1)"
c -b "$(jar voditelj)" "$BASE/projekti/1/uredi" > "$TMP/form.html"
name=$(html field name < "$TMP/form.html")
desc=$(html field description < "$TMP/form.html")
client=$(html field client_id < "$TMP/form.html")
manager=$(html field manager_id < "$TMP/form.html")
code=$(vrati_projekt voditelj 1 "$name" "Opis $PAYLOAD_S" "$client" "$manager")
if [ "$code" != "302" ]; then
    echo "   Voditelj nije mogao spremiti opis (HTTP $code), napad se ne može izvesti."
    rezultat_greska
fi
if c -b "$(jar klijent1)" "$BASE/projekti/1" | grep -qF "$PAYLOAD_S"; then
    nalaz "opis se prikazuje neescapiran: $PAYLOAD_S"
else
    ok "opis je escapiran"
fi
info "opis projekta 1 vraćen (HTTP $(vrati_projekt voditelj 1 "$name" "$desc" "$client" "$manager"))"

naslov "iskoristivost u pregledniku"
csp=$(c -I -b "$(jar klijent1)" "$BASE/projekti/1" | tr -d '\r' | grep -i '^content-security-policy:' \
      | cut -d' ' -f2-)
info "CSP: ${csp:-nema}"
if printf '%s' "$csp" | grep -q "script-src 'self'" && ! printf '%s' "$csp" | grep -q "unsafe-inline"; then
    info "inline skripte i on* atributi blokirani su CSP-om; izvršava se samo skripta s istog"
    info "izvora, npr. JS datoteka učitana kroz nesiguran upload (vidi 04-upload)"
else
    info "CSP ne blokira inline skripte: XSS je izravno iskoristiv u pregledniku"
fi

rezultat
