#!/bin/sh
# Aplikacijski korisnik baze s minimalnim pravima (Z-15, T21):
# samo SELECT, INSERT, UPDATE i DELETE nad tablicama portala, bez prava na shemu.
set -eu

# NAMJERNA GREŠKA 8 (v1): lozinka aplikacijskog korisnika baze zapisana u kodu
APP_DB_PASSWORD="Portal-App-2024-v1"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v app_password="$APP_DB_PASSWORD" -v db_name="$POSTGRES_DB" <<'EOSQL'
REVOKE ALL ON DATABASE :"db_name" FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;

CREATE ROLE portal_app LOGIN PASSWORD :'app_password'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION;

GRANT CONNECT ON DATABASE :"db_name" TO portal_app;
GRANT USAGE ON SCHEMA public TO portal_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON users, projects, documents, login_attempts TO portal_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO portal_app;
EOSQL
