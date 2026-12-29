// Render finals.html to a PNG and a one-page PDF sized to the content.
// NODE_PATH=$(npm root -g) node recap/2026/render_finals.js <outdir>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2] || '.';
  const src = 'file://' + path.resolve(__dirname, 'finals.html');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 2 });
  await p.goto(src);
  const el = await p.$('#f1');
  await el.screenshot({ path: path.join(out, 'BDI-2026-Final-Preview.png') });
  const h = (await el.boundingBox()).height;
  await p.evaluate(() => { document.body.style.background = '#142334'; document.querySelector('section.page').style.margin = '0'; });
  await p.pdf({ path: path.join(out, 'BDI-2026-Final-Preview.pdf'), width: '820px', height: Math.ceil(h) + 2 + 'px', printBackground: true, pageRanges: '1' });
  console.log('height', h);
  await b.close();
})();
