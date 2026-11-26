// Renderiza poster.html em PNG/JPG 1080x1350 (Instagram retrato)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: +(process.argv[3]||1) });
  await p.goto('file://' + path.resolve(__dirname, process.argv[4]||'poster.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
  await p.screenshot({ path: process.argv[2] || 'post.png' }); await b.close();
})();
