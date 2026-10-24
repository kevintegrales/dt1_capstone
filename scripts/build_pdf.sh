#!/usr/bin/env bash
# Genera docs/simulador_explicado.pdf desde docs/simulador_explicado.md.
# Requiere pandoc y Node con Playwright (Chromium). Uso: bash scripts/build_pdf.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
cd "$ROOT/docs"
pandoc simulador_explicado.md --from gfm+tex_math_dollars --to html5 --standalone --mathml \
  --embed-resources --metadata title="El simulador explicado paso a paso" \
  --css "$ROOT/scripts/pdf.css" -o "$TMP/doc.html"
node "$ROOT/scripts/html_to_pdf.js" "$TMP/doc.html" "$ROOT/docs/simulador_explicado.pdf"
rm -rf "$TMP"
echo "Listo: docs/simulador_explicado.pdf"
