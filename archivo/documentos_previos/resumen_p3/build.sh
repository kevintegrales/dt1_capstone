#!/usr/bin/env bash
# Genera archivo/documentos_previos/resumen_p3/resumen_p3.pdf (requiere pandoc y Node con Playwright).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."
cd "$HERE"
TMP="$(mktemp -d)"
pandoc resumen_p3.md --from markdown+tex_math_dollars --to html5 --standalone --mathml --embed-resources \
  --css "$ROOT/scripts/pdf.css" --css estilo.css -o "$TMP/doc.html"
node "$ROOT/scripts/html_to_pdf.js" "$TMP/doc.html" "$HERE/resumen_p3.pdf"
rm -rf "$TMP"
echo "Listo: archivo/documentos_previos/resumen_p3/resumen_p3.pdf"
