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
const pages = { steps: '/stories/' + steps, home: '/', today: '/today/', story: '/stories/' + lead, figure: '/stories/' + fig, tracker: '/next-24-months.html', standards: '/standards.html', conversations: '/conversations.html', about: '/about/', missing: '/404.html', foryou: '/for-you.html', tools: '/tools.html' };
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
        while (walk.nextNode()) { const t = walk.currentNode, p = t.parentElement; if (!t.data.trim() || !p || /SCRIPT|STYLE|OPTION/.test(p.tagName) || !vis(p)) continue; const f = parseFloat(getComputedStyle(p).fontSize); if (f < 13.45 && !p.closest('.hero-kicker,.hit-tag')) small[p.className + '|' + p.tagName + '|' + f] = t.data.trim().slice(0, 40); }
        document.querySelectorAll('a[href],button,summary,input,select').forEach(e => {
          if (!vis(e)) return; const r = e.getBoundingClientRect(), s = getComputedStyle(e);
          const inline = s.display === 'inline' || e.closest('p,h1,h2,h3,li span,td,.x-ref'); // links inside sentences and headings are exempt, as in WCAG 2.5.8
          if (!inline && (r.height < 43.5 || r.width < 40)) tap.push((e.className || e.tagName) + ' "' + (e.innerText || e.ariaLabel || '').trim().slice(0, 28) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
        });
        const h = document.querySelector('#daily-h'), wide = document.documentElement.scrollWidth - innerWidth;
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

// The behaviours a reader depends on, on the homepage as redesigned on 28 December 2026.
const b = await chromium.launch(), page = await (await b.newContext({ viewport: { width: 390, height: 664 } })).newPage();
const ok = (name, cond) => { report.push({ behaviour: name, ok: !!cond }); if (!cond) fail.push('behaviour: ' + name); };
page.setDefaultTimeout(5000);
const part = async (label, f) => { try { await f(); } catch (e) { fail.push('behaviour stopped: ' + label + ': ' + String(e).split('\n')[0]); } };
await part('site', async () => {
  await page.goto(base + '/');
  ok('Home: five stories, each with its headline link', await page.$$eval('#ss .x-st', x => x.length === 5 && x.every(e => e.querySelector('h3 a[href^="/stories/"]'))));
  await page.goto(base + '/today/');
  ok('Today: every story and brief has a visual', await page.$$eval('.x-st,.x-br', x => x.length === 19 && x.every(e => e.querySelector('.v img,.v .v-num,.v .v-ch,.v .v-st,.v .v-ic'))));
  await page.click('.x-fil [data-int=money]');
  ok('Money filter hides other stories', await page.$$eval('#ss .x-st:not([hidden])', x => x.every(e => e.dataset.t.includes('money')) && x.length > 0));
  await page.reload();
  ok('Filter is remembered after a reload', (await page.getAttribute('.x-fil [data-int=money]', 'aria-pressed')) === 'true');
  await page.click('.x-fil [data-int=all]');
  await page.click('#ss h2 a');
  await page.click('main .sv');
  await page.goto(base + '/saved.html');
  ok('Saved page lists it', (await page.innerText('#sl')).includes('Example Labs'));
  await page.goto(base + '/next-24-months.html');
  await page.click('[data-sv=shut]');
  ok('Closed filter shows closed predictions only', await page.$$eval('.x-en:not([hidden])', x => x.length > 0 && x.every(e => e.dataset.state === 'shut')));
  await page.goto(base + '/next-24-months.html#SH-902');
  ok('A link to one prediction opens its evidence', await page.$eval('#SH-902 .x-more', d => d.open));
});
await part('briefs', async () => {
  const p = await (await b.newContext({ viewport: { width: 390, height: 664 }, isMobile: true, hasTouch: true })).newPage(); p.setDefaultTimeout(5000);
  await p.goto(base + '/today/');
  const shown = () => p.$$eval('#bs .x-br', x => x.filter(e => e.offsetHeight).length);
  ok('Today on a phone: six briefs first', (await shown()) === 6);
  await p.tap('#mb');
  ok('Today on a phone: the button shows all twelve', (await shown()) === 12 && !(await p.isVisible('#mb')));
  ok('Small drawings are not cut', await p.$$eval('#bs summary .v-st, #bs summary .v-num', x => x.every(e => { const f = e.closest('.v'); return e.offsetHeight <= f.clientHeight + 1; })));
});
await part('search', async () => {
  const p = await (await b.newContext({ viewport: { width: 360, height: 664 } })).newPage(); p.setDefaultTimeout(5000);
  await p.goto(base + '/');
  await p.click('.mh [data-open=find]');
  const tries = await p.$$eval('.sug button', x => x.map(e => e.textContent));
  ok('Search offers six ideas', tries.length === 6);
  for (const t of tries) { await p.fill('#q', t); ok('Search idea finds something: ' + t, (await p.$$('#qr a')).length > 0); }
  await p.goto(base + '/search.html?q=interview');
  ok('A search address opens the search', (await p.$$('#qr a')).length > 0);
  await p.screenshot({ path: 'visual-out/search-p360.jpg', type: 'jpeg', quality: 72 });
});
await part('no script', async () => {
  const p = await (await b.newContext({ javaScriptEnabled: false, viewport: { width: 390, height: 664 } })).newPage();
  await p.goto(base + '/');
  ok('News is readable without JavaScript', (await p.innerText('#ss')).includes('Placeholder Data'));
});
// The one-file version, opened from disk as it would be on a phone and on a computer.
if (fs.existsSync(out + '/onefile.html')) for (const [size, width, height] of [['p390', 390, 664], ['d1366', 1366, 768]]) await part('one file ' + size, async () => {
  const at = 'One file ' + size + ': ', c1 = await b.newContext({ viewport: { width, height }, isMobile: size[0] === 'p', hasTouch: size[0] === 'p' }), p1 = await c1.newPage(), bad = [];
  p1.setDefaultTimeout(5000); p1.on('pageerror', e => bad.push(String(e)));
  await p1.goto('file://' + fs.realpathSync(out + '/onefile.html')); await p1.waitForTimeout(600);
  ok(at + 'opens on the homepage', (await p1.innerText('#daily-h')).includes('Example Labs'));
  ok(at + 'says it is not live', (await p1.innerText('.x-rib')).includes('Not live'));
  ok(at + 'photos show', await p1.$eval('.hero-cover img', i => i.complete && i.naturalWidth > 50));
  await p1.screenshot({ path: `${out}/onefile-${size}.jpg`, type: 'jpeg', quality: 55, fullPage: true, scale: 'css' });
  await p1.click('#daily-h a');
  ok(at + 'opens the story', (await p1.innerText('h1')).includes('Example Labs') && (await p1.$('#sources')) !== null);
  ok(at + 'story fits', await p1.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await p1.goBack();
  ok(at + 'back returns home', (await p1.$('#daily-h')) !== null);
  await p1.click('.x-rib a[data-go=today]');
  const n = await p1.$$eval('#ss h2 a', x => x.map(e => e.dataset.go));
  ok(at + 'all seven stories open inside the file', n.length === 7 && n.every(x => /^story-/.test(x || '')));
  await p1.click('.x-rib a[data-go=said-vs-happened]');
  ok(at + 'opens the predictions', (await p1.innerText('h1')) === 'Said vs Happened');
  await p1.click('.mh [data-open=find]'); await p1.fill('#q', 'Placeholder'); await p1.click('#qr a.qh');
  ok(at + 'search opens a result', (await p1.innerText('h1')).includes('Placeholder Data'));
  ok(at + 'no script errors ' + bad.join(' | '), !bad.length);
});
await b.close();

fs.writeFileSync(out + '/report.json', JSON.stringify({ fail, report }, null, 1));
report.filter(r => r.axe).forEach(r => r.axe.forEach(v => console.log('axe note:', r.size, r.name, v.id, v.impact, v.n, v.eg[0])));
console.log(fail.length ? 'PROBLEMS\n' + fail.join('\n') : 'All checks passed');
process.exitCode = fail.length ? 1 : 0;
