#!/usr/bin/env bash
# Genera el PDF de un documento de docs/ (por defecto, los dos explicativos y la guía de lectura).
# Requiere pandoc y Node con Playwright (Chromium).
# Uso: bash scripts/pdf/build_pdf.sh [simulador_explicado | mpc_explicado ...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DOCS=("$@")
if [ ${#DOCS[@]} -eq 0 ]; then DOCS=(simulador_explicado mpc_explicado guia_de_lectura); fi
cd "$ROOT/docs"
for NAME in "${DOCS[@]}"; do
  TMP="$(mktemp -d)"
  TITLE="$(head -1 "$NAME.md" | sed 's/^# //')"
  pandoc "$NAME.md" --from gfm+tex_math_dollars --to html5 --standalone --mathml \
    --embed-resources --metadata title="$TITLE" \
    --css "$ROOT/scripts/pdf.css" -o "$TMP/doc.html"
  node "$ROOT/scripts/html_to_pdf.js" "$TMP/doc.html" "$ROOT/docs/$NAME.pdf"
  rm -rf "$TMP"
  echo "Listo: docs/$NAME.pdf"
done
