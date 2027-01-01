/* kunalai.in: small behaviours for the blueprint v2.0 pages. Nothing here sends data anywhere. */
(() => {
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const say = t => { const e = document.getElementById('toast'); if (!e) return; e.textContent = t; e.classList.add('on'); clearTimeout(say.t); say.t = setTimeout(() => e.classList.remove('on'), 2200); };

  document.addEventListener('click', async e => {
    const share = e.target.closest('[data-share]');
    if (share) {
      if (window.ONEFILE) return say('Sharing works once the site is live');
      const url = new URL(share.dataset.share, location.href).href;
      if (navigator.share) { try { await navigator.share({ title: share.dataset.title, url }); } catch (x) { /* closed by the reader */ } return; }
      try { await navigator.clipboard.writeText(url); say('Link copied'); } catch (x) { say('Copy the address from your browser'); }
      return;
    }
    const f = e.target.closest('[data-sv]');
    if (f) {
      $$('[data-sv]').forEach(b => b.setAttribute('aria-pressed', b === f));
      $$('.x-en[data-state]').forEach(a => { a.hidden = f.dataset.sv !== 'all' && a.dataset.state !== f.dataset.sv; });
      $$('.x-grp').forEach(g => { g.hidden = !$$('.x-en', g).some(a => !a.hidden); });
    }
  });

  // A video loads nothing from YouTube until play is pressed. In the one-file preview it opens on YouTube instead.
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-yt]');
    if (!a || window.ONEFILE || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    const box = a.querySelector('.v') || a, f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1&playsinline=1&rel=0';
    f.title = a.dataset.title; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true; f.referrerPolicy = 'strict-origin-when-cross-origin';
    $$('iframe[data-on]').forEach(x => x.remove()); // one sound at a time
    f.dataset.on = 1; box.append(f); f.focus();
  });

  // Clips play silently, only while they are on screen. Charts draw once. window.look runs again when the preview swaps pages.
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches || (navigator.connection && navigator.connection.saveData);
  const turn = (box, on, held) => {
    const v = box.querySelector('video'), b = box.querySelector('.x-pp');
    if (held !== undefined) box.dataset.held = held ? 1 : '';
    if (on && !v.src) v.src = v.dataset.src;
    if (on) v.play().catch(() => box.classList.remove('on')); else v.pause();
    box.classList.toggle('on', on); b.setAttribute('aria-label', on ? 'Pause the clip' : 'Play the clip');
  };
  document.addEventListener('click', e => { const b = e.target.closest('.x-pp'); if (b) { const box = b.closest('.x-loop'), on = !box.classList.contains('on'); turn(box, on, !on); } });
  const seen = 'IntersectionObserver' in window ? new IntersectionObserver(l => l.forEach(x => {
    if (x.target.classList.contains('v-ch')) { if (x.isIntersecting) { x.target.classList.add('v-go'); seen.unobserve(x.target); } } else if (!calm && !x.target.dataset.held) turn(x.target, x.isIntersecting);
  }), { threshold: .35 }) : null;
  // Covers past the edge of the screen load when the row slides towards them.
  const late = seen ? new IntersectionObserver(l => l.forEach(x => { if (x.isIntersecting) { x.target.src = x.target.dataset.late; x.target.removeAttribute('data-late'); late.unobserve(x.target); } }), { rootMargin: '300px 60px' }) : null;
  window.look = () => { $$('img[data-late]').forEach(x => (late ? late.observe(x) : (x.src = x.dataset.late))); $$('.v-ch,.x-loop').forEach(x => (seen ? seen.observe(x) : x.classList.add('v-go'))); };
  window.look();

  // A link such as /next-24-months.html#SH-002 opens that prediction's evidence.
  window.openTarget = () => {
    let t = null;
    try { t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); } catch (x) { return; }
    if (!t) return;
    const d = t.tagName === 'DETAILS' ? t : t.querySelector('.x-more');
    if (d) d.open = true;
  };
  window.openTarget();
  addEventListener('hashchange', window.openTarget);
})();
