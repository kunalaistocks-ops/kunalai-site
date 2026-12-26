// Opens the sample site in a real browser at four widths. Writes screenshots and report.json.
// Fails on: sideways scroll, serious accessibility faults, text under 13.5px, small tap targets, layout shift, a hidden lead headline.
import { chromium, webkit } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import fs from 'node:fs';

const base = process.env.BASE || 'http://127.0.0.1:8080';
const out = 'visual-out';
fs.mkdirSync(out, { recursive: true });
const story = fs.readdirSync('stories').filter(f => fs.readFileSync('stories/' + f, 'utf8').includes('example.com/sample-')).sort();
const lead = story.find(f => fs.readFileSync('stories/' + f, 'utf8').includes('>The Daily One<') && f.startsWith('example-labs')) || story[0];
const fig = story.find(f => f.startsWith('sampleland')) || story[1];
const steps = story.find(f => f.startsWith('ministry-floats')) || story[2];
const pages = { steps: '/stories/' + steps, home: '/', today: '/today.html', story: '/stories/' + lead, figure: '/stories/' + fig, tracker: '/next-24-months.html', standards: '/standards.html', conversations: '/conversations.html', about: '/about/', missing: '/404.html', foryou: '/for-you.html', tools: '/tools.html' };
const sizes = { p360: [360, 740], p390: [390, 664], t768: [768, 1024], d1366: [1366, 768] };
const report = [], fail = [];

for (const [engine, type] of [['chromium', chromium], ['webkit', webkit]]) {
  const browser = await type.launch();
  for (const [size, [width, height]] of Object.entries(sizes)) {
    if (engine === 'webkit' && size !== 'p390') continue;
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: size[0] === 'p' ? 2 : 1, hasTouch: size[0] === 'p', isMobile: size[0] === 'p' });
    for (const [name, url] of Object.entries(pages)) {
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(String(e)));
      page.on('response', r => { if (r.status() >= 400 && r.url().startsWith(base) && name !== 'missing') errors.push(r.status() + ' ' + r.url()); });
      await page.addInitScript(() => { window.__cls = 0; try { new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__cls += e.value; })).observe({ type: 'layout-shift', buffered: true }); } catch (x) {} });
      await page.goto(base + url, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      // Read down the page once, as a reader would, so that late pictures load and any shift they cause is counted.
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } scrollTo(0, 0); });
      await page.waitForTimeout(900);
      const m = await page.evaluate(() => {
        const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && !e.closest('[hidden],[aria-hidden=true],dialog:not([open]),.skip'); };
        const small = {}, tap = [];
        const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        while (walk.nextNode()) { const t = walk.currentNode, p = t.parentElement; if (!t.data.trim() || !p || /SCRIPT|STYLE|OPTION/.test(p.tagName) || !vis(p)) continue; const f = parseFloat(getComputedStyle(p).fontSize); if (f < 13.45) small[p.className + '|' + p.tagName + '|' + f] = t.data.trim().slice(0, 40); }
        document.querySelectorAll('a[href],button,summary,input,select').forEach(e => {
          if (!vis(e)) return; const r = e.getBoundingClientRect(), s = getComputedStyle(e);
          const inline = s.display === 'inline' || e.closest('p,h1,h2,h3,li span,td,.x-ref'); // links inside sentences and headings are exempt, as in WCAG 2.5.8
          if (!inline && (r.height < 43.5 || r.width < 40)) tap.push((e.className || e.tagName) + ' "' + (e.innerText || e.ariaLabel || '').trim().slice(0, 28) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
        });
        const h = document.querySelector('.x-one h2'), wide = document.documentElement.scrollWidth - innerWidth;
        const over = wide > 0 ? [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest('.x-fil,.kd-tabs,.discovery-nav,nav,.x-reel')).slice(0, 5).map(e => e.tagName + '.' + e.className) : [];
        const bar = document.querySelector('.bar5'), low = bar && getComputedStyle(bar).display !== 'none' ? bar.getBoundingClientRect().top : innerHeight;
        return { wide, over, small, tap: [...new Set(tap)], cls: +(window.__cls || 0).toFixed(4), lead: h ? { bottom: Math.round(h.getBoundingClientRect().bottom), limit: Math.round(low) } : null, height: document.documentElement.scrollHeight };
      });
      const row = { engine, size, name, ...m, errors };
      if (engine === 'chromium' && (size === 'p390' || size === 'd1366')) {
        const ax = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']).analyze();
        row.axe = ax.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, eg: v.nodes.slice(0, 3).map(n => n.target.join(' ') + ' :: ' + (n.any[0]?.message || n.failureSummary || '').slice(0, 160)) }));
      }
      report.push(row);
      const at = `${engine} ${size} ${name}`;
      if (m.wide > 0) fail.push(`${at}: scrolls sideways by ${m.wide}px ${m.over}`);
      if (Object.keys(m.small).length) fail.push(`${at}: small text ${JSON.stringify(m.small)}`);
      if (size[0] === 'p' && m.tap.length) fail.push(`${at}: small targets ${m.tap.join('; ')}`);
      if (m.cls > 0.1) fail.push(`${at}: layout shift ${m.cls}`);
      if (name === 'home' && size === 'p390' && m.lead && m.lead.bottom > m.lead.limit) fail.push(`${at}: lead headline ends at ${m.lead.bottom}, screen ends at ${m.lead.limit}`);
      if (errors.length) fail.push(`${at}: ${errors.join('; ')}`);
      (row.axe || []).filter(v => /serious|critical/.test(v.impact)).forEach(v => fail.push(`${at}: axe ${v.id} x${v.n} ${v.eg[0]}`));
      await page.screenshot({ path: `${out}/${name}-${size}-${engine}-top.png` });
      if (size !== 'p360') await page.screenshot({ path: `${out}/${name}-${size}-${engine}-full.png`, fullPage: true, scale: 'css' });
      if (engine === 'chromium' && process.env.PRINT) await page.screenshot({ path: `${out}/${name}-${size}.jpg`, type: 'jpeg', quality: 55, fullPage: true, scale: 'css' });
      if (engine === 'chromium' && size === 'p390' && (name === 'home' || name === 'tracker')) {
        await page.evaluate(() => document.querySelectorAll('.x-src,.x-br,.x-more').forEach((d, i) => { if (i % 3 === 0) d.open = true; }));
        await page.screenshot({ path: `${out}/${name}-${size}-${engine}-open.png`, fullPage: true, scale: 'css' });
      }
      await page.close();
    }
    await ctx.close();
  }
  await browser.close();
}

// The behaviours a reader depends on.
const b = await chromium.launch(), page = await (await b.newContext({ viewport: { width: 390, height: 664 } })).newPage();
const ok = (name, cond) => { report.push({ behaviour: name, ok: !!cond }); if (!cond) fail.push('behaviour: ' + name); };
await page.goto(base + '/');
await page.click('.x-fil [data-int=money]');
ok('Money filter hides other stories', (await page.$$eval('#ss .x-st:not([hidden])', x => x.every(e => e.dataset.t.includes('money')) && x.length > 0)));
await page.reload();
ok('Filter is remembered after a reload', (await page.getAttribute('.x-fil [data-int=money]', 'aria-pressed')) === 'true');
await page.click('.x-fil [data-int=all]');
await page.click('.x-one .sv');
ok('Save marks the story', (await page.getAttribute('.x-one .sv', 'aria-pressed')) === 'true');
await page.goto(base + '/saved.html');
ok('Saved page lists it', (await page.innerText('#sl')).includes('Example Labs'));
await page.goto(base + '/next-24-months.html');
await page.click('[data-sv=shut]');
ok('Closed filter shows closed predictions only', (await page.$$eval('.x-en:not([hidden])', x => x.length > 0 && x.every(e => e.dataset.state === 'shut'))));
await page.goto(base + '/next-24-months.html#SH-902');
ok('A link to one prediction opens its evidence', await page.$eval('#SH-902 .x-more', d => d.open));
// Faults first seen on a real Galaxy S24 and iPhone 15, 26 December 2026. Run on the site and on the one-file version.
const phone = async (label, url, width) => {
  const p = await (await b.newContext({ viewport: { width, height: 664 }, isMobile: true, hasTouch: true })).newPage();
  await p.goto(url);
  const shown = () => p.$$eval('#bs .x-br', x => x.filter(e => e.offsetHeight).length);
  ok(label + ': six briefs show at first', (await shown()) === 6);
  ok(label + ': the button is there', await p.isVisible('#mb'));
  await p.tap('#mb');
  ok(label + ': the button shows all twelve', (await shown()) === 12 && !(await p.isVisible('#mb')));
  ok(label + ': the date is on the promise line', (await p.isVisible('.x-prom p')) && /15 Jan/.test(await p.innerText('.x-prom p')) && await p.$eval('.x-prom', e => e.scrollWidth <= e.clientWidth && e.offsetHeight < 48));
  await p.evaluate(() => scrollTo(0, 0));
  await p.tap('.x-one .sv');
  await p.tap('.bar5 a[data-bar=saved]');
  await p.waitForSelector('#sl .si2');
  ok(label + ': Saved says The Daily One', (await p.innerText('#sl .k')) === 'The Daily One');
  ok(label + ': Saved lines are close', await p.$eval('#sl .m', e => { const s = getComputedStyle(e); return s.display === 'block' && parseFloat(s.lineHeight) / parseFloat(s.fontSize) < 1.45; }));
  await p.goBack();
  await p.waitForSelector('.x-one');
  ok(label + ': one tab looks open after Back', await p.$$eval('.bar5 a', x => { const c = e => getComputedStyle(e), on = c(x[0]).color; return x.filter(e => e.hasAttribute('aria-current')).length === 1 && x.filter(e => c(e).color === on || c(e).boxShadow !== 'none').length === 1; }));
};
for (const w of [360, 393]) {
  await phone('Site at ' + w, base + '/', w);
  if (fs.existsSync(out + '/onefile.html')) await phone('One file at ' + w, 'file://' + fs.realpathSync(out + '/onefile.html'), w);
}
{ // The shorts row slides, and its late covers arrive
  const p = await (await b.newContext({ viewport: { width: 390, height: 664 } })).newPage();
  await p.goto(base + '/');
  await p.$eval('.x-reel', e => e.scrollIntoView({ block: 'center' }));
  await p.$eval('.x-reel', async e => { for (let x = 0; x < e.scrollWidth; x += 150) { e.scrollLeft = x; await new Promise(r => setTimeout(r, 60)); } });
  await p.waitForTimeout(300);
  ok('Sliding the shorts row loads every cover', !(await p.$('.x-reel img[data-late]')));
}
{ // Pictures, video and movement
  const p = await (await b.newContext({ viewport: { width: 390, height: 664 } })).newPage(), third = [];
  p.on('request', r => { if (/youtube|doubleclick|google/.test(new URL(r.url()).hostname)) third.push(r.url()); });
  await p.goto(base + '/');
  ok('Every story and brief has a visual', await p.$$eval('.x-one,.x-st,.x-br', x => x.length === 19 && x.every(e => e.querySelector('.v img,.v .v-num,.v .v-ch,.v .v-st,.v .v-ic'))));
  ok('Nothing asks YouTube for a player before play is pressed', !third.length);
  await p.$eval('.x-loop', e => e.scrollIntoView({ block: 'center' }));
  await p.waitForTimeout(900);
  ok('The clip plays silently on screen', await p.$eval('.x-loop video', v => !v.paused && v.muted));
  await p.click('.x-pp');
  ok('The clip can be paused', await p.$eval('.x-loop video', v => v.paused));
  await p.click('.x-wl .x-play');
  ok('Play opens the video in the page', (await p.$('.x-wl iframe[src*="youtube-nocookie.com/embed/"]')) !== null && p.url() === base + '/');
  const calm = await (await b.newContext({ viewport: { width: 390, height: 664 }, reducedMotion: 'reduce' })).newPage();
  await calm.goto(base + '/');
  await calm.$eval('.x-loop', e => e.scrollIntoView({ block: 'center' }));
  await calm.waitForTimeout(600);
  ok('Reduced motion: the clip stays still', await calm.$eval('.x-loop video', v => v.paused));
}
{ // Search shows pictures, the header has one button on phones, and the prediction dates share one row
  const p = await (await b.newContext({ viewport: { width: 360, height: 664 } })).newPage();
  await p.goto(base + '/');
  ok('360: only Subscribe is in the header', !(await p.isVisible('.mh .free-tools-cta')) && await p.isVisible('.mh .sb'));
  const y = await p.$$eval('.x-svh .x-time dl>div', x => x.map(e => Math.round(e.getBoundingClientRect().top)));
  ok('360: the prediction dates share one row', y.length > 1 && new Set(y).size === 1);
  await p.click('[data-open=find]');
  await p.fill('#q', 'sample');
  ok('Late covers wait for the row to slide', await p.$$eval('.x-reel img[data-late]', x => x.length) >= 3);
  ok('Every search result has a picture', await p.$$eval('.qh', x => x.length > 5 && x.every(e => e.querySelector('.pv .v img,.pv .v svg,.pv .v .v-num,.pv .v .v-ch'))));
  await p.waitForTimeout(700);
  await p.screenshot({ path: 'visual-out/search-p360.jpg', type: 'jpeg', quality: 72 });
}
const nojs = await (await b.newContext({ javaScriptEnabled: false, viewport: { width: 390, height: 664 } })).newPage();
await nojs.goto(base + '/');
ok('News is readable without JavaScript', (await nojs.innerText('#ss')).includes('Placeholder Data'));

// The one-file version, opened from disk as it would be on a phone.
if (fs.existsSync(out + '/onefile.html')) {
  const c1 = await b.newContext({ viewport: { width: 390, height: 664 }, isMobile: true, hasTouch: true }), p1 = await c1.newPage(), bad = [];
  p1.on('pageerror', e => bad.push(String(e)));
  await p1.goto('file://' + fs.realpathSync(out + '/onefile.html'));
  ok('One file: opens on the homepage', (await p1.innerText('.x-one h2')).includes('Example Labs'));
  await p1.click('.x-one .sv');
  await p1.click('.x-one h2 a');
  ok('One file: opens the story', (await p1.innerText('h1')).includes('Example Labs') && (await p1.$('#sources')) !== null);
  ok('One file: story fits the phone', await p1.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await p1.click('.x-meta a');
  await p1.waitForTimeout(150);
  ok('One file: source link scrolls', await p1.evaluate(() => scrollY > 500));
  await p1.goBack();
  ok('One file: back returns home', (await p1.$('.x-one')) !== null);
  await p1.click('.x-svh .x-go');
  ok('One file: opens the predictions', (await p1.innerText('h1')) === 'Said vs Happened');
  await p1.click('.bar5 a[href*=saved]');
  ok('One file: saved story is listed', (await p1.innerText('#sl')).includes('Example Labs'));
  await p1.click('#sl a');
  ok('One file: saved link opens the story', (await p1.innerText('h1')).includes('Example Labs'));
  await p1.click('.mh [data-open=find]'); await p1.fill('#q', 'Placeholder'); await p1.click('#qr a.qh');
  ok('One file: search opens a result', (await p1.innerText('h1')).includes('Placeholder Data'));
  ok('One file: no script errors ' + bad.join(' | '), !bad.length);
  await p1.screenshot({ path: out + '/onefile-p390.jpg', type: 'jpeg', quality: 55 });
}
await b.close();

fs.writeFileSync(out + '/report.json', JSON.stringify({ fail, report }, null, 1));
report.filter(r => r.axe).forEach(r => r.axe.forEach(v => console.log('axe note:', r.size, r.name, v.id, v.impact, v.n, v.eg[0])));
console.log(fail.length ? 'PROBLEMS\n' + fail.join('\n') : 'All checks passed');
process.exitCode = fail.length ? 1 : 0;
