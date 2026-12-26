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
