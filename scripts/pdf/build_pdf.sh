#!/usr/bin/env bash
# Genera el PDF de uno o más documentos Markdown, al lado del original.
# Requiere pandoc y Node con Playwright (Chromium).
# Uso: bash scripts/pdf/build_pdf.sh [docs/simulador_explicado.md docs/mpc_explicado.md ...]
#      (sin argumentos: los dos documentos explicativos de docs/)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$AQUI/../.." && pwd)"
DOCS=("$@")
if [ ${#DOCS[@]} -eq 0 ]; then DOCS=("$ROOT/docs/simulador_explicado.md" "$ROOT/docs/mpc_explicado.md"); fi
for DOC in "${DOCS[@]}"; do
  DOC="$(realpath "$DOC")"
  TMP="$(mktemp -d)"
  TITLE="$(head -1 "$DOC" | sed 's/^# //')"
  # pandoc corre en la carpeta del documento: ahí se resuelven sus figuras
  (cd "$(dirname "$DOC")" && pandoc "$DOC" --from gfm+tex_math_dollars --to html5 --standalone --mathml \
    --embed-resources --metadata title="$TITLE" --css "$AQUI/pdf.css" -o "$TMP/doc.html")
  node "$AQUI/html_to_pdf.js" "$TMP/doc.html" "${DOC%.md}.pdf"
  rm -rf "$TMP"
  echo "Listo: ${DOC%.md}.pdf"
done
