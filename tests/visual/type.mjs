// Text sizes on eight pages, before and after a change to the type scale. Needs the older build on port 8081 and this one on 8080.
// Fails if a page uses a text size outside the scale, scrolls sideways, cuts text off, or puts well over 80 characters on a line of running text.
import { chromium } from 'playwright';
import fs from 'node:fs';
fs.mkdirSync('type-out', { recursive: true });
const story = fs.readdirSync('stories').find(f => f.startsWith('example-labs'));
const pages = { home: '/', story: '/stories/' + story, today: '/today.html', standards: '/standards.html', tracker: '/next-24-months.html', about: '/about/', tools: '/tools.html', newsletter: '/newsletter.html' };
const sizes = { d1280: [1280, 800], d1440: [1440, 900], d1920: [1920, 1080], p390: [390, 844] };
const b = await chromium.launch(); const out = []; let bad = 0;
for (const [side, port] of [['before', 8081], ['after', 8080]]) for (const [size, [width, height]] of Object.entries(sizes)) {
  const ctx = await b.newContext({ viewport: { width, height }, isMobile: size === 'p390', hasTouch: size === 'p390' });
  for (const [name, url] of Object.entries(pages)) {
    const p = await ctx.newPage(); await p.goto(`http://127.0.0.1:${port}${url}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    await p.evaluate(async () => { for (let y = 0; y < Math.min(6000, document.body.scrollHeight); y += 700) { scrollTo(0, y); await new Promise(r => setTimeout(r, 25)); } scrollTo(0, 0); }); await p.waitForTimeout(500);
    const m = await p.evaluate(() => {
      const root = getComputedStyle(document.documentElement), probe = document.createElement('i'); document.body.append(probe);
      const scale = ['s', 'm', 'b', 'r', '1', '2', '3', '4'].map(t => { probe.style.fontSize = `var(--t-${t})`; return +parseFloat(getComputedStyle(probe).fontSize).toFixed(1); }); probe.remove();
      const hist = {}, off = {}, cut = [], long = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && !e.closest('[hidden],[aria-hidden=true],dialog:not([open]),.skip'); };
      while (w.nextNode()) { const t = w.currentNode.data.trim(), e = w.currentNode.parentElement; if (!t || !e || /SCRIPT|STYLE|OPTION/.test(e.tagName) || !vis(e)) continue;
        const f = +parseFloat(getComputedStyle(e).fontSize).toFixed(1); hist[f] = (hist[f] || 0) + t.length;
        if (!scale.some(s => Math.abs(s - f) < .15) && !e.closest('.wm,.bar5,[class^="v-"],[class*=" v-"],.v,.mh,.mind-number,.nl-cover,.feature-art') && !e.matches('sup,small')) off[f + ' ' + e.tagName + '.' + e.className] = t.slice(0, 30); }
      document.querySelectorAll('h1,h2,h3,p,a,button').forEach(e => { if (vis(e) && getComputedStyle(e).overflow === 'hidden' && !/clamp|line/.test(getComputedStyle(e).display) && getComputedStyle(e).webkitLineClamp === 'none' && e.scrollHeight > e.clientHeight + 3) cut.push(e.className + ':' + e.innerText.slice(0, 30)); });
      document.querySelectorAll('p').forEach(e => { if (!vis(e) || e.innerText.length < 200) return; const s = getComputedStyle(e), lines = Math.round(e.getBoundingClientRect().height / parseFloat(s.lineHeight)); const c = e.innerText.length / Math.max(1, lines - .4); if (c > 92) long.push(Math.round(c) + ' ' + e.innerText.slice(0, 40)); });
      document.querySelectorAll('.an p').forEach(e => { if (vis(e) && getComputedStyle(e).aspectRatio !== 'auto') cut.push('text in a picture box: ' + e.innerText.slice(0, 30)); });
      const h = document.querySelector('.x-one h2') || document.querySelector('h1'), fs = q => { const e = document.querySelector(q); return e ? parseFloat(getComputedStyle(e).fontSize).toFixed(1) : ''; };
      return { hist, off, cut, long: long.slice(0, 4), wide: document.documentElement.scrollWidth - innerWidth, head: h ? h.tagName + ' ' + parseFloat(getComputedStyle(h).fontSize).toFixed(1) : '', height: document.documentElement.scrollHeight };
    });
    out.push({ side, size, name, ...m });
    if (side === 'after') { if (m.wide > 0 || m.cut.length || Object.keys(m.off).length || m.long.length) { bad = 1; console.log('TYPE PROBLEM', size, name, JSON.stringify({ wide: m.wide, cut: m.cut, off: m.off, long: m.long })); } }
    const deep = size === 'd1440' ? 1900 : size === 'p390' ? 1700 : height;
    if (side === 'after' || size === 'd1440') await p.screenshot({ path: `type-out/${side}-${name}-${size}.jpg`, type: 'jpeg', quality: 62, fullPage: true, clip: { x: 0, y: 0, width, height: Math.min(deep, m.height) } });
    await p.close();
  }
  await ctx.close();
}
await b.close(); fs.writeFileSync('type-out/type.json', JSON.stringify(out, null, 1));
for (const r of out) console.log('TYPE', r.side.padEnd(6), r.size, r.name.padEnd(10), r.head.padEnd(8), 'page', String(r.height).padStart(5), Object.entries(r.hist).sort((x, y) => x[0] - y[0]).map(([k, v]) => k + ':' + v).join(' '));
process.exit(bad);
