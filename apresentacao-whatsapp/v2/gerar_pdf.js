// Gera o PDF (texto vetorial) e prévias das páginas a partir de apresentacao.html.
// Uso: node gerar_pdf.js [arquivo.html] [saida.pdf] [pasta-previas]
//   padrão: apresentacao.html → ../apresentacao-pablo-kellermann.pdf, previas/
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const dir = __dirname;
  const [html = 'apresentacao.html', pdf = 'apresentacao-pablo-kellermann.pdf', prev = 'previas'] = process.argv.slice(2);
  require('fs').mkdirSync(path.join(dir, prev), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, html));
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: path.join(dir, '..', pdf),
    width: '1080px', height: '1350px', printBackground: true, preferCSSPageSize: true,
  });
  const n = await page.locator('section.page').count();
  for (let i = 0; i < n; i++) {
    await page.locator('section.page').nth(i).screenshot({ path: path.join(dir, prev, `${String(i + 1).padStart(2, '0')}.jpg`), quality: 88 });
  }
  await browser.close();
  console.log('ok', n, 'páginas');
})();
