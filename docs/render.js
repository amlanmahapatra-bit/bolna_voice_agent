// Renders docs/pitch-deck.html to PDF. Usage: node docs/render.js [preview.png]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await pg.goto('file://' + path.join(__dirname, 'pitch-deck.html'));
  await pg.pdf({ path: path.join(__dirname, 'pitch-deck.pdf'), width: '1280px', height: '720px', printBackground: true });
  const over = await pg.evaluate(() => [...document.querySelectorAll('section')].map((s, i) => [i + 1, Math.max(...[...s.children].filter(c => !c.classList.contains('src')).map(c => c.getBoundingClientRect().bottom)) - s.getBoundingClientRect().top]).filter(x => x[1] > 675));
  console.log('slides', await pg.locator('section').count(), 'overflow', JSON.stringify(over));
  if (process.argv[2]) await pg.screenshot({ path: process.argv[2], fullPage: true });
  await b.close();
})();
