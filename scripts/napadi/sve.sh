#!/usr/bin/env bash
# Pokreće sve skripte napada redom i ispisuje sažetak.
# Izlazni kod: 0 ako su sve ZAŠTIĆENO, inače 1.
set -uo pipefail
DIR=$(cd "$(dirname "$0")" && pwd)
NAPADI_COOKIES=$(mktemp -d)
export NAPADI_COOKIES
trap 'rm -rf "$NAPADI_COOKIES"' EXIT

declare -a IMENA REZULTATI
for skripta in "$DIR"/0[1-9]-*.sh; do
    ime=$(basename "$skripta" .sh)
    echo "################ $ime ################"
    "$skripta"
    case $? in
        0) r="ZAŠTIĆENO" ;;
        1) r="RANJIVO" ;;
        *) r="NIJE IZVEDENO" ;;
    esac
    IMENA+=("$ime"); REZULTATI+=("$r")
    echo
done

echo "================ SAŽETAK ================"
printf '| %-22s | %-13s |\n' "Napad" "Rezultat"
printf '|%s|%s|\n' "------------------------" "---------------"
izlaz=0
for i in "${!IMENA[@]}"; do
    printf '| %-22s | %-13s |\n' "${IMENA[$i]}" "${REZULTATI[$i]}"
    [ "${REZULTATI[$i]}" = "ZAŠTIĆENO" ] || izlaz=1
done
exit $izlaz
