# Zajedničke funkcije za skripte napada. Učitava se naredbom: . "$(dirname "$0")/lib.sh"
#
# Varijable okruženja:
#   BASE_URL        adresa portala (zadano https://127.0.0.1:8443)
#   NAPADI_COOKIES  direktorij s kolačićima; sve.sh ga dijeli među skriptama da se
#                   korisnici ne prijavljuju iznova (limit nginxa na POST /prijava)
#
# Izlazni kodovi skripti: 0 ZAŠTIĆENO, 1 RANJIVO, 2 napad se nije mogao izvesti.

set -uo pipefail

NAPADI_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$NAPADI_DIR/../.." && pwd)
cd "$ROOT" || exit 2

BASE=${BASE_URL:-https://127.0.0.1:8443}
if [ -z "${NAPADI_COOKIES:-}" ]; then
    NAPADI_COOKIES=$(mktemp -d)
    trap 'rm -rf "$NAPADI_COOKIES"' EXIT
fi
TMP=$(mktemp -d "$NAPADI_COOKIES/tmp.XXXXXX")

if [ -f .env ]; then
    set -a; . ./.env; set +a
fi

NALAZI=0

# Referer s istog izvora kao preglednik: Flask-WTF uz HTTPS provjerava i Referer (WTF_CSRF_SSL_STRICT).
# Napad s tuđeg izvora zadaje svoj Referer s -H, koji ima prednost.
c() { curl -sk --max-time 30 --referer "$BASE/" "$@"; }
html() { python3 "$NAPADI_DIR/html_util.py" "$@"; }
dc() { docker compose "$@"; }

naslov() { printf '\n== %s\n' "$*"; }
info() { printf '   %s\n' "$*"; }
nalaz() { NALAZI=$((NALAZI + 1)); printf '   [!] %s\n' "$*"; }
ok() { printf '   [ok] %s\n' "$*"; }

lozinka_za() {
    case "$1" in
        voditelj) echo "${SEED_VODITELJ_PASSWORD:-}" ;;
        klijent1) echo "${SEED_KLIJENT1_PASSWORD:-}" ;;
        klijent2) echo "${SEED_KLIJENT2_PASSWORD:-}" ;;
        *) echo "" ;;
    esac
}

# Testni pomoćni korak: briše zapise o pokušajima prijave da blokada (5 u 15 minuta)
# od prethodnih pokretanja ne ometa napade. Aplikacija i blokada se ne mijenjaju.
ocisti_blokade() {
    dc exec -T db psql -q -U portal_admin -d portal -c "DELETE FROM login_attempts" >/dev/null 2>&1 || true
}

# jar KORISNIK -> putanja do datoteke s kolačićima
jar() { echo "$NAPADI_COOKIES/$1.jar"; }

prijavljen() {
    [ "$(c -b "$(jar "$1")" -o /dev/null -w '%{http_code}' "$BASE/projekti")" = "200" ]
}

# prijava KORISNIK [LOZINKA] -> 0 ako je prijava uspjela; CSRF token se šalje ako postoji
prijava() {
    local user=$1 pass=${2:-$(lozinka_za "$1")} j token code
    j=$(jar "$user")
    if [ -f "$j" ] && prijavljen "$user"; then
        return 0
    fi
    rm -f "$j"
    token=$(c -c "$j" -b "$j" "$BASE/prijava" | html csrf)
    code=$(c -c "$j" -b "$j" -o /dev/null -w '%{http_code}' "$BASE/prijava" \
        --data-urlencode "csrf_token=$token" --data-urlencode "username=$user" \
        --data-urlencode "password=$pass")
    if [ "$code" = "302" ] && prijavljen "$user"; then
        return 0
    fi
    rm -f "$j"
    return 1
}

trazi_prijavu() {
    if ! prijava "$1"; then
        echo "   Prijava korisnika $1 nije uspjela, napad se ne može izvesti."
        rezultat_greska
    fi
}

# csrf_sa KORISNIK PUTANJA -> CSRF token iz stranice (prazno ako ga nema).
# Kolačić se sprema (-c) jer Flask-WTF pri prvom tokenu zapisuje tajnu u sesiju.
csrf_sa() { c -b "$(jar "$1")" -c "$(jar "$1")" "$BASE$2" | html csrf; }

# Legitimna izmjena projekta (s CSRF tokenom ako postoji); ispisuje HTTP kod (302 = spremljeno).
vrati_projekt() {
    local user=$1 pid=$2 name=$3 desc=$4 client=$5 manager=$6 token
    token=$(csrf_sa "$user" "/projekti/$pid/uredi")
    c -b "$(jar "$user")" -c "$(jar "$user")" -o /dev/null -w '%{http_code}' "$BASE/projekti/$pid/uredi" \
        --data-urlencode "csrf_token=$token" --data-urlencode "name=$name" \
        --data-urlencode "description=$desc" -d "client_id=$client" -d "manager_id=$manager"
}

# obrisi_dokumente KORISNIK PROJEKT UZORAK -> briše dokumente projekta čiji naziv sadrži uzorak
obrisi_dokumente() {
    local user=$1 pid=$2 uzorak=$3 page id token
    page=$(c -b "$(jar "$user")" -c "$(jar "$user")" "$BASE/projekti/$pid")
    token=$(printf '%s' "$page" | html csrf)
    printf '%s' "$page" | html cells | grep -F -- "$uzorak" | cut -d'|' -f1 | while read -r id; do
        [ -n "$id" ] && c -b "$(jar "$user")" -o /dev/null -X POST \
            --data-urlencode "csrf_token=$token" "$BASE/dokumenti/$id/obrisi"
    done
}

rezultat() {
    local ime
    ime=$(basename "$0" .sh)
    echo
    if [ "$NALAZI" -gt 0 ]; then
        echo "REZULTAT $ime: RANJIVO ($NALAZI nalaza)"
        exit 1
    fi
    echo "REZULTAT $ime: ZAŠTIĆENO"
    exit 0
}

rezultat_greska() {
    echo
    echo "REZULTAT $(basename "$0" .sh): NIJE IZVEDENO"
    exit 2
}

if ! c -o /dev/null "$BASE/prijava"; then
    echo "Portal nije dostupan na $BASE."
    rezultat_greska
fi
ocisti_blokade
