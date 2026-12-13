#!/bin/sh
# Stvara .env s nasumičnim tajnama ako ne postoji. .env je u .gitignore.
set -eu
cd "$(dirname "$0")/.."
if [ -f .env ]; then
    echo ".env već postoji, ne mijenjam ga." >&2
    exit 0
fi
umask 077
rand() { python3 -c "import secrets; print(secrets.token_$1)"; }
{
    echo "SECRET_KEY=$(rand 'hex(32)')"
    echo "POSTGRES_PASSWORD=$(rand 'urlsafe(24)')"
    echo "APP_DB_PASSWORD=$(rand 'urlsafe(24)')"
    echo "SEED_VODITELJ_PASSWORD=$(rand 'urlsafe(18)')"
    echo "SEED_KLIJENT1_PASSWORD=$(rand 'urlsafe(18)')"
    echo "SEED_KLIJENT2_PASSWORD=$(rand 'urlsafe(18)')"
} > .env
echo ".env je izrađen."
