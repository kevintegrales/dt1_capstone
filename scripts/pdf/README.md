# Conversión a PDF

`build_pdf.sh` convierte documentos Markdown a PDF, con sus figuras y ecuaciones, y los deja junto al original. Usa
`pdf.css` para el estilo y `html_to_pdf.js` para imprimir. Requiere pandoc y Node con Playwright.

```bash
bash scripts/pdf/build_pdf.sh docs/mpc_explicado.md
```
