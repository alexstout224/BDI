// Render recap.html to one PNG per page and a combined PDF.
// NODE_PATH=$(npm root -g) node recap/2026/render.js <outdir>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2] || '.';
  const src = 'file://' + path.resolve(__dirname, 'recap.html');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 2 });
  await p.goto(src);
  const names = ['1-recap', '2-league-1', '3-league-2', '4-awards', '5-playoff-preview'];
  const ids = ['p1', 'p2', 'p3', 'p4', 'p5'];
  const heights = [];
  for (let i = 0; i < ids.length; i++) {
    const el = await p.$('#' + ids[i]);
    await el.screenshot({ path: path.join(out, `BDI-2026-Recap-${names[i]}.png`) });
    heights.push((await el.boundingBox()).height);
  }
  // PDF: one page per section, each sized to its content
  for (let i = 0; i < ids.length; i++) {
    const q = await b.newPage();
    await q.goto(src);
    await q.evaluate((keep) => {
      document.querySelectorAll('section.page').forEach(s => { if (s.id !== keep) s.remove(); });
      document.body.style.background = '#142334';
      document.querySelector('section.page').style.margin = '0';
    }, ids[i]);
    await q.pdf({ path: path.join(out, `_p${i}.pdf`), width: '820px', height: Math.ceil(heights[i]) + 2 + 'px', printBackground: true, pageRanges: '1' });
    await q.close();
  }
  await b.close();
  console.log('heights', heights.map(Math.round).join(', '));
})();
