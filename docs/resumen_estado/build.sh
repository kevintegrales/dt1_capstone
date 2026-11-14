#!/usr/bin/env bash
# Compila los dos resúmenes (requiere pdflatex con babel-spanish, tcolorbox, xltabular y lmodern).
set -euo pipefail
cd "$(dirname "$0")"
for f in resumen_corto resumen_detallado guia_datos_hupa; do
  pdflatex -interaction=nonstopmode "$f.tex" >/dev/null
  pdflatex -interaction=nonstopmode "$f.tex" >/dev/null
  pdflatex -interaction=nonstopmode "$f.tex" | grep -E "Output written|^!" || true
done
rm -f *.aux *.log *.out *.toc
