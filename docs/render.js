// Renders docs/pitch-deck.html to PDF and checks layout.
// Usage: node docs/render.js [dir-for-page-PNGs]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await pg.goto('file://' + path.join(__dirname, 'pitch-deck.html'));
  await pg.evaluate(() => document.fonts.ready);
  await pg.pdf({ path: path.join(__dirname, 'pitch-deck.pdf'), width: '1280px', height: '720px', printBackground: true });
  // Flags content outside its slide, content running into the footnote, clipped boxes and small text.
  const issues = await pg.evaluate(() => [...document.querySelectorAll('section')].flatMap((s, i) => {
    const r = s.getBoundingClientRect(), out = [];
    const src = s.querySelector('.src');
    const floor = src ? src.getBoundingClientRect().top - 4 : r.bottom;
    s.querySelectorAll('*').forEach(e => {
      const q = e.getBoundingClientRect(), name = e.tagName + '.' + (e.getAttribute('class') || '') + ' ' + e.textContent.slice(0, 30);
      if (!q.width) return;
      if (q.right > r.right + 1 || q.bottom > r.bottom + 1) out.push([i + 1, 'outside', name]);
      if (e.closest('main') && q.bottom > floor) out.push([i + 1, 'hits footnote', name]);
      if (e.clientHeight && e.tagName !== 'I' && (e.scrollHeight > e.clientHeight + 3 + parseFloat(getComputedStyle(e).fontSize) * 0.2 || e.scrollWidth > e.clientWidth + 3)) out.push([i + 1, 'clipped', name]);
      const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (own && !e.closest('.src') && parseFloat(getComputedStyle(e).fontSize) < 13) out.push([i + 1, 'small text', name]);
    });
    return out;
  }));
  console.log('slides', await pg.locator('section').count(), 'issues', JSON.stringify(issues));
  if (process.argv[2]) {
    const all = pg.locator('section');
    for (let i = 0; i < await all.count(); i++) await all.nth(i).screenshot({ path: path.join(process.argv[2], `p${String(i + 1).padStart(2, '0')}.png`) });
  }
  await b.close();
})();
