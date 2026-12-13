#!/usr/bin/env bash
# Greška 9: debug način i curenje informacija kroz greške (Z-14, T14). WSTG-ERRH-01, WSTG-CONF-02.
. "$(dirname "$0")/lib.sh"
trazi_prijavu klijent1

naslov "greška u obradi zahtjeva (apostrof u pretrazi)"
code=$(c -b "$(jar klijent1)" -G "$BASE/projekti/pretraga" --data-urlencode "q='" -o "$TMP/odg.html" -w '%{http_code}')
info "HTTP $code"
if grep -qE 'Werkzeug Debugger|Traceback \(most recent call last\)' "$TMP/odg.html"; then
    nalaz "odgovor sadrži stack trace i Werkzeug debugger"
    grep -oE 'File &quot;/app/[^&]+|File "/app/[^"]+' "$TMP/odg.html" | sort -u | head -3 | sed 's/^/       /'
else
    ok "nema stack tracea u odgovoru"
fi

naslov "konzola debuggera /console"
code=$(c -o "$TMP/console.html" -w '%{http_code}' "$BASE/console")
info "HTTP $code"
if [ "$code" = "200" ] && grep -qF 'Werkzeug Debugger' "$TMP/console.html"; then
    nalaz "interaktivna konzola debuggera je dostupna (zaštita je samo PIN iz loga)"
else
    ok "konzola nije dostupna"
fi

naslov "poslužitelj u kontejneru aplikacije"
cmd=$(dc exec -T app sh -c 'tr "\0" " " < /proc/1/cmdline' 2>/dev/null)
info "PID 1: $cmd"
case "$cmd" in
    *gunicorn*) ok "aplikacija radi pod gunicornom" ;;
    *) nalaz "aplikacija ne radi pod gunicornom (razvojni poslužitelj)" ;;
esac

rezultat
