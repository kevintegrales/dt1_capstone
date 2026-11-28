#!/usr/bin/env bash
# Genera docs/paper/paper.pdf: pandoc → HTML con MathML → PDF con Playwright (como scripts/build_pdf.sh).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
TMP="$(mktemp -d)"
cd "$HERE"
pandoc paper.md --from markdown+tex_math_dollars --to html5 --standalone --mathml --embed-resources \
  --resource-path="$HERE" --css "$HERE/paper.css" -o "$TMP/paper.html"
node "$ROOT/scripts/html_to_pdf.js" "$TMP/paper.html" "$HERE/paper.pdf"
rm -rf "$TMP"
echo "Listo: docs/paper/paper.pdf"
