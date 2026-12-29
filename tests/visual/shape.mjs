// Layout test for a draft that must not be published: every letter in shape.html has been swapped, only the lengths are real.
// Opens each page at phone and computer width. Fails on sideways scroll, cut text or a script error.
import { chromium } from 'playwright';
import fs from 'node:fs';
fs.mkdirSync('shape-out', { recursive: true });
const url = 'file://' + fs.realpathSync('tests/visual/shape.html'), b = await chromium.launch(); let bad = 0;
for (const [size, width, height] of [['p390', 390, 844], ['d1366', 1366, 768]]) {
  const p = await b.newPage({ viewport: { width, height }, isMobile: size === 'p390', hasTouch: size === 'p390' }), errors = [];
  p.on('pageerror', e => errors.push(String(e)));
  await p.goto(url); await p.waitForTimeout(500);
  const names = await p.$$eval('template[data-p]', x => x.map(t => t.dataset.p));
  for (const n of names.filter(x => /^(home|today|story-|said|standards)/.test(x))) {
    await p.goto('about:blank'); await p.goto(url + '#' + n); await p.waitForTimeout(500);
    const r = await p.evaluate(() => {
      const cut = []; document.querySelectorAll('main h1,main h2,main h3,main p,main a,main li,main .v-num,main .v-st,main .v-ch').forEach(e => { const q = e.getBoundingClientRect(), s = getComputedStyle(e); if (q.width > 1 && !e.closest('.vh,.skip') && s.overflow === 'hidden' && s.webkitLineClamp === 'none' && (e.scrollHeight > e.clientHeight + 3 || e.scrollWidth > e.clientWidth + 3)) cut.push(e.tagName + '.' + e.className); });
      return { wide: document.documentElement.scrollWidth - innerWidth, cut, height: document.documentElement.scrollHeight };
    });
    const tiles = await p.$$eval('#bs summary .v-st, #bs summary .v-num', x => x.filter(e => e.offsetHeight && e.offsetHeight > e.closest('.v').clientHeight + 1).length); if (tiles) r.cut.push(tiles + ' brief drawings');
    if (n === 'today' && size === 'p390' && await p.isVisible('#mb')) await p.tap('#mb');
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } scrollTo(0, 0); }); await p.waitForTimeout(900);
    const fault = r.wide > 0 || r.cut.length; if (fault) bad = 1;
    console.log('SHAPE', size, n, fault ? 'PROBLEM ' + JSON.stringify(r) : 'ok', r.height);
    if (/^(home|today|story-[1-7]$)/.test(n)) await p.screenshot({ path: `shape-out/shape-${n}-${size}.jpg`, type: 'jpeg', quality: 45, fullPage: true });
  }
  if (errors.length) { bad = 1; console.log('SHAPE', size, 'script errors', errors.join(' | ')); }
  await p.close();
}
await b.close(); process.exit(bad);
