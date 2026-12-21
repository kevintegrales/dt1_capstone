// Exporta diapositivas.html a PDF (1920×1080) y a un PNG por diapositiva (para Canva).
// Uso: node archivo/presentaciones/presentacion_3/exportar.js
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto("file://" + path.join(dir, "diapositivas.html"), { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(dir, "diapositivas.pdf"), width: "1920px", height: "1080px", printBackground: true });
  const slides = await page.$$("section.slide");
  for (let i = 0; i < slides.length; i++) {
    await slides[i].screenshot({ path: path.join(dir, "png", `diapo_${String(i + 1).padStart(2, "0")}.png`) });
  }
  await browser.close();
  console.log(`Listo: ${slides.length} diapositivas`);
})();
