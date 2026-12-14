#!/usr/bin/env bash
# Gera um certificado HTTPS autoassinado para www.meusistema.local (uso em rede local/VM).
# Uso: bash deploy/gerar_certificado.sh [pasta_destino]
set -e
DIR="${1:-/etc/ssl/meusistema}"
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

$SUDO mkdir -p "$DIR"
$SUDO openssl req -x509 -nodes -newkey rsa:2048 -days 825 \
    -keyout "$DIR/meusistema.key" -out "$DIR/meusistema.crt" \
    -subj "/CN=www.meusistema.local" \
    -addext "subjectAltName=DNS:www.meusistema.local,DNS:meusistema.local"
$SUDO chmod 600 "$DIR/meusistema.key"
echo "Certificado criado em $DIR"
