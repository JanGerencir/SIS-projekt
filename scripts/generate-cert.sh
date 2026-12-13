#!/bin/sh
# Samopotpisani TLS certifikat za lokalni rad. Certifikat i ključ nisu u Gitu.
set -eu
cd "$(dirname "$0")/.."
mkdir -p nginx/certs
if [ -f nginx/certs/portal.crt ] && [ -f nginx/certs/portal.key ]; then
    echo "Certifikat već postoji: nginx/certs/portal.crt" >&2
    exit 0
fi
openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 365 \
    -subj "/CN=localhost/O=TechNova (lokalno)" \
    -addext "subjectAltName=DNS:localhost,DNS:nginx,IP:127.0.0.1" \
    -keyout nginx/certs/portal.key -out nginx/certs/portal.crt 2>/dev/null
chmod 644 nginx/certs/portal.crt
chmod 600 nginx/certs/portal.key
echo "Certifikat je izrađen: nginx/certs/portal.crt"
