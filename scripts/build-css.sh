#!/usr/bin/env bash
# Compila Tailwind a ventas/static/css/tailwind.css.
#
# Uso:
#   ./scripts/build-css.sh            compila una vez, minificado
#   ./scripts/build-css.sh --watch    recompila al guardar
#
# No requiere Node ni internet: usa el binario vendorizado en tools/tailwind/.

set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENTRADA="$RAIZ/assets/css/input.css"
SALIDA="$RAIZ/ventas/static/css/tailwind.css"

# El binario puede estar en dos sitios:
#   1. tools/tailwind/  -> desarrollo en el host, vendorizado a mano
#   2. PATH             -> contenedor, instalado por el Dockerfile
if [[ -x "$RAIZ/tools/tailwind/tailwindcss" ]]; then
  BIN="$RAIZ/tools/tailwind/tailwindcss"
elif command -v tailwindcss >/dev/null 2>&1; then
  BIN="$(command -v tailwindcss)"
else
  echo "error: no se encontro el binario de Tailwind." >&2
  echo "  en el host:    descargalo segun tools/tailwind/VERSION" >&2
  echo "  en el contenedor: reconstruye la imagen (lo instala el Dockerfile)" >&2
  exit 1
fi

if [[ ! -f "$ENTRADA" ]]; then
  echo "error: falta $ENTRADA" >&2
  exit 1
fi

ARGS=(-i "$ENTRADA" -o "$SALIDA" --cwd "$RAIZ")

if [[ "${1:-}" == "--watch" ]]; then
  ARGS+=(--watch --poll=500)
else
  ARGS+=(--minify)
fi

"$BIN" "${ARGS[@]}"

if [[ "${1:-}" != "--watch" ]]; then
  echo "ok: $SALIDA ($(wc -c <"$SALIDA") bytes)"
fi
