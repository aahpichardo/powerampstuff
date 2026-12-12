#!/usr/bin/env bash
# Descarga los recursos de Poweramp contra los que se enlaza la skin.
#
# La skin NO incluye recursos de Poweramp: aapt2 los usa como referencia de
# compilación (-I). Este zip es el que publica el autor de Poweramp en el
# repositorio oficial: https://github.com/maxmpz/powerampapi
#
# Uso:  ./scripts/fetch-poweramp-resources.sh [build]
#       ./scripts/fetch-poweramp-resources.sh 1039

set -euo pipefail

BUILD="${1:-1035}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/vendor/poweramp-resources.zip"
URL="https://raw.githubusercontent.com/maxmpz/powerampapi/master/Poweramp-build-${BUILD}-resources.zip"

mkdir -p "$ROOT/vendor"

if [[ -f "$DEST" ]]; then
    echo "Ya existe $DEST"
    exit 0
fi

echo "Descargando recursos de Poweramp build $BUILD..."
curl -fL --retry 3 -o "$DEST.tmp" "$URL"
mv "$DEST.tmp" "$DEST"
echo "Listo: $DEST"
