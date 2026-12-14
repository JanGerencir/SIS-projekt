#!/usr/bin/env bash
# Ručni testovi po OWASP WSTG-u (IDOR, upload, prava uloga, CSRF), izvedeni curlom.
# Ispisuje markdown tablicu; "Očekivano" je ponašanje sigurne verzije prema Z-09, Z-10, Z-11.
#   scripts/skeniranje/rucni.sh > reports/v1/rucni/curl.md
NAPADI_COOKIES=$(mktemp -d); export NAPADI_COOKIES
. "$(dirname "$0")/../napadi/lib.sh"
trap 'rm -rf "$NAPADI_COOKIES"' EXIT
for u in klijent1 klijent2 voditelj; do trazi_prijavu "$u" >/dev/null; done
K1=$(jar klijent1); K2=$(jar klijent2); V=$(jar voditelj)
UID_K1=$(dc exec -T db psql -tA -U portal_admin -d portal -c "SELECT id FROM users WHERE username='klijent1'")
code() { c -o /dev/null -w '%{http_code}' "$@"; }

PROSLO=0; PALO=0
echo "| ID | WSTG | Test | Očekivano | Dobiveno | Rezultat |"
echo "|---|---|---|---|---|---|"
t() {   # t ID WSTG OPIS OCEKIVANO DOBIVENO
    local r
    if [ "$4" = "$5" ]; then r="prošao"; PROSLO=$((PROSLO + 1)); else r="**PAO**"; PALO=$((PALO + 1)); fi
    echo "| $1 | $2 | $3 | $4 | $5 | $r |"
}

# priprema: klijent2 učitava ugovor u svoj projekt 3
printf '%%PDF-1.4\n%% rucni test\n%%%%EOF\n' > "$TMP/ugovor.pdf"
c -b "$K2" -o /dev/null "$BASE/projekti/3/dokumenti" -F "csrf_token=$(csrf_sa klijent2 /projekti/3)" \
  -F "file=@$TMP/ugovor.pdf;filename=ugovor-rucni.pdf;type=application/pdf"
DOC=$(c -b "$K2" "$BASE/projekti/3" | html cells | grep -F 'ugovor-rucni.pdf' | cut -d'|' -f1 | tail -1)

# --- IDOR (WSTG-ATHZ-04) --------------------------------------------------------------
t M-01 ATHZ-04 "klijent1: tuđi projekt /projekti/3" 404 "$(code -b "$K1" "$BASE/projekti/3")"
t M-02 ATHZ-04 "klijent1: projekt bez voditelja /projekti/4" 404 "$(code -b "$K1" "$BASE/projekti/4")"
t M-03 ATHZ-04 "klijent1: tuđi dokument /dokumenti/$DOC" 404 "$(code -b "$K1" "$BASE/dokumenti/$DOC")"
t M-04 ATHZ-04 "voditelj: nedodijeljeni projekt /projekti/4" 404 "$(code -b "$V" "$BASE/projekti/4")"
t M-05 ATHZ-04 "tuđi i nepostojeći projekt daju isti kod" "$(code -b "$K1" "$BASE/projekti/999999")" \
  "$(code -b "$K1" "$BASE/projekti/3")"
t M-06 ATHZ-04 "klijent1: upload u tuđi projekt 3" 404 "$(code -b "$K1" "$BASE/projekti/3/dokumenti" \
  -F "csrf_token=$(csrf_sa klijent1 /projekti/1)" -F "file=@$TMP/ugovor.pdf;type=application/pdf")"

# --- upload (WSTG-BUSL-08, BUSL-09) -----------------------------------------------------
up() {  # up DATOTEKA IME TIP -> HTTP kod
    code -b "$K1" "$BASE/projekti/1/dokumenti" -F "csrf_token=$(csrf_sa klijent1 /projekti/1)" \
         -F "file=@$1;filename=$2;type=$3"
}
printf '<html><body>rucni</body></html>' > "$TMP/s.html"
printf '<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>' > "$TMP/s.svg"
head -c 5300000 /dev/zero > "$TMP/velik.pdf"
t M-07 BUSL-08 "HTML datoteka (text/html)" 400 "$(up "$TMP/s.html" rucni.html text/html)"
t M-08 BUSL-08 "SVG s onload (image/svg+xml)" 400 "$(up "$TMP/s.svg" rucni.svg image/svg+xml)"
t M-09 BUSL-08 "HTML kao .pdf i application/pdf (bez %PDF-)" 400 "$(up "$TMP/s.html" rucni-lazni.pdf application/pdf)"
t M-10 BUSL-08 "PDF veći od 5 MB" 413 "$(up "$TMP/velik.pdf" velik.pdf application/pdf)"
up "$TMP/ugovor.pdf" "../../../../tmp/rucni-traversal.pdf" application/pdf >/dev/null
stored=$(dc exec -T db psql -tA -U portal_admin -d portal -c \
         "SELECT stored_name FROM documents ORDER BY id DESC LIMIT 1")
t M-11 BUSL-09 "ime ../../../../tmp/… ne određuje putanju na disku" "ne" \
  "$(dc exec -T app test -f /tmp/rucni-traversal.pdf && echo da || echo ne)"
t M-12 BUSL-09 "ime na disku generira poslužitelj (UUID)" "da" \
  "$(echo "$stored" | grep -qE '^[0-9a-f]{32}\.pdf$' && echo da || echo "ne ($stored)")"
t M-13 BUSL-09 "učitana datoteka dostupna izravno bez prijave (/static/uploads/rucni.html)" 404 \
  "$(curl -sk -o /dev/null -w '%{http_code}' "$BASE/static/uploads/rucni.html")"
hdr=$(c -b "$K2" -D - -o /dev/null "$BASE/dokumenti/$DOC" | tr -d '\r')
t M-14 BUSL-09 "preuzimanje: attachment, application/pdf, nosniff" "da" \
  "$(echo "$hdr" | grep -qi '^content-disposition: attachment' && echo "$hdr" | grep -qi '^content-type: application/pdf' \
     && echo "$hdr" | grep -qi '^x-content-type-options: nosniff' && echo da || echo ne)"

# --- prava uloga (WSTG-ATHZ-02, ATHZ-03) -----------------------------------------------
t M-15 ATHZ-02 "bez prijave: /projekti preusmjerava na prijavu" 302 "$(code "$BASE/projekti")"
t M-16 ATHZ-03 "klijent1: /admin/korisnici" 403 "$(code -b "$K1" "$BASE/admin/korisnici")"
t M-17 ATHZ-03 "voditelj: /admin/korisnici" 403 "$(code -b "$V" "$BASE/admin/korisnici")"
t M-18 ATHZ-03 "klijent1: POST /admin/korisnici/novi (novi administrator)" 403 \
  "$(code -b "$K1" "$BASE/admin/korisnici/novi" --data-urlencode "csrf_token=$(csrf_sa klijent1 /projekti)" \
     -d username=rucni-admin -d password=Rucni-admin-lozinka-1 -d role=administrator)"
t M-19 ATHZ-03 "klijent1: POST vlastite uloge u administrator" 403 \
  "$(code -b "$K1" "$BASE/admin/korisnici/$UID_K1/uredi" --data-urlencode "csrf_token=$(csrf_sa klijent1 /projekti)" \
     -d role=administrator -d is_active=y)"
t M-20 ATHZ-03 "klijent1: /projekti/novi" 403 "$(code -b "$K1" "$BASE/projekti/novi")"
t M-21 ATHZ-03 "klijent1: /projekti/1/uredi (svoj projekt)" 403 "$(code -b "$K1" "$BASE/projekti/1/uredi")"
t M-22 ATHZ-03 "voditelj: POST /projekti/4/obrisi" 403 \
  "$(code -b "$V" -X POST --data-urlencode "csrf_token=$(csrf_sa voditelj /projekti)" "$BASE/projekti/4/obrisi")"

# --- CSRF (WSTG-SESS-05) ----------------------------------------------------------------
t M-23 SESS-05 "forma za uređivanje ima csrf_token" "da" \
  "$([ -n "$(csrf_sa voditelj /projekti/1/uredi)" ] && echo da || echo ne)"
form=$(c -b "$V" "$BASE/projekti/1/uredi")
name=$(printf '%s' "$form" | html field name); cid=$(printf '%s' "$form" | html field client_id)
mid=$(printf '%s' "$form" | html field manager_id)
edit() { code -b "$V" "$BASE/projekti/1/uredi" -H "Origin: https://napadac.example" \
              --data-urlencode "name=$name" -d description=CSRF -d "client_id=$cid" -d "manager_id=$mid" "$@"; }
t M-24 SESS-05 "POST bez tokena (Origin: napadac.example)" 400 "$(edit)"
t M-25 SESS-05 "POST s tokenom iz druge sesije (klijent1)" 400 \
  "$(edit --data-urlencode "csrf_token=$(csrf_sa klijent1 /projekti/1)")"
t M-26 SESS-05 "odjava GET zahtjevom" 405 "$(code -b "$V" "$BASE/odjava")"
samesite=$(c -b "$V" -D - -o /dev/null "$BASE/projekti" | tr -d '\r' | grep -io 'samesite=[a-z]*' | head -1)
t M-27 SESS-05 "kolačić sesije SameSite (zaštita u pregledniku)" "SameSite=Lax" "${samesite:-nema}"

# čišćenje
obrisi_dokumente voditelj 1 "rucni"
obrisi_dokumente voditelj 3 "ugovor-rucni"
dc exec -T app rm -f /tmp/rucni-traversal.pdf 2>/dev/null
echo
echo "Ukupno: $PROSLO prošlo, $PALO palo."
