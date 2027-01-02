#!/bin/sh
# Without a real certificate in /certs, a self-signed one is made: enough for localhost and CI.
set -e
if [ ! -s /certs/fullchain.pem ] || [ ! -s /certs/privkey.pem ]; then
    echo "No certificate in /certs: creating a self-signed one for localhost"
    openssl req -x509 -newkey rsa:2048 -nodes -days 365 -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
        -keyout /certs/privkey.pem -out /certs/fullchain.pem 2>/dev/null
    chmod 600 /certs/privkey.pem
fi
