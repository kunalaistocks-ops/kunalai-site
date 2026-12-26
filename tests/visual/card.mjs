// A picture of the Said vs Happened card when no clip is approved, on a phone and a computer. Fails if it is cut or moves the page sideways.
import { chromium } from 'playwright';
const b = await chromium.launch(); let bad = 0;
for (const [size, width] of [['p360', 360], ['p390', 390], ['d1366', 1366]]) {
  const p = await b.newPage({ viewport: { width, height: 800 }, deviceScaleFactor: 2 });
  await p.goto('http://127.0.0.1:8080/', { waitUntil: 'load' });
  const c = p.locator('.x-svh').first(); await c.scrollIntoViewIfNeeded();
  const r = await p.evaluate(() => { const s = document.querySelector('.v-still'); return { wide: document.documentElement.scrollWidth > innerWidth, cut: !s || s.scrollWidth > s.clientWidth + 1 || s.scrollHeight > s.clientHeight + 1 }; });
  if (r.wide || r.cut) { bad = 1; console.log('card without clip', size, r); }
  if (size !== 'p360') await c.screenshot({ path: `visual-out/card-${size}.jpg`, type: 'jpeg', quality: 70 });
}
await b.close(); process.exit(bad);
