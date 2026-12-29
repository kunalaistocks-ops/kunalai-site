#!/usr/bin/env python3
"""Puts a built preview into one HTML file that opens offline on a phone.

Usage: python3 tests/visual/bundle.py OUTPUT.html [TITLE]     Run it in the folder of a preview build.
The real page code runs in it. Pages not in the file open on the live site.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

OUT, TITLE = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "KunalAI.in preview"
LIVE = "https://kunalai.in"
rd = lambda p: Path(p).read_text(encoding="utf-8")
ix = json.loads(re.search(r"\[.*\]", rd("ix.js"), re.S).group(0))

pages = {"home": ("index.html", ["/", "/index.html"]), "today": ("today/index.html", ["/today/", "/today.html"]), "said-vs-happened": ("next-24-months.html", ["/next-24-months.html"]),
         "standards": ("standards.html", ["/standards.html"]), "conversations": ("conversations.html", ["/conversations.html"]), "about": ("about/index.html", ["/about/", "/about.html"]), "contact": ("contact/index.html", ["/contact/"]),
         "for-you": ("for-you.html", ["/for-you.html"]), "saved": ("saved.html", ["/saved.html"]), "future-of-work": ("work.html", ["/work.html"]), "free-tools": ("tools.html", ["/tools.html"]), "newsletter": ("newsletter.html", ["/newsletter.html"]),
         "not-found": ("404.html", ["/404.html"])}
pages = {k: v for k, v in pages.items() if Path(v[0]).exists()}
home = rd("index.html")
for n, u in enumerate(dict.fromkeys(re.findall(r'<h[123][^>]*><a href="(/stories/[^"]+)"', home + rd("today/index.html"))), 1):
    pages[f"story-{n}"] = (u.lstrip("/"), [u])
dated = re.search(r'/today/(\d{4}-\d\d-\d\d)\.html#', home + rd("ix.js"))
if dated:
    pages["today"][1].append(f"/today/{dated.group(1)}.html")
where = {u: k for k, (_, us) in pages.items() for u in us}


def uri(path, kind):
    return f"data:{kind};base64," + base64.b64encode(Path(path.lstrip("/")).read_bytes()).decode()


MEDIA, BLANK = {}, "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="


def keep(p):
    MEDIA.setdefault(p, uri(p, {"mp4": "video/mp4", "webp": "image/webp"}.get(p.rsplit(".", 1)[-1], "image/jpeg")))
    return list(MEDIA).index(p)


def links(s):
    """A link to a page in this file becomes its name. Any other link opens the live site."""
    def fix(m):
        path, _, frag = html.unescape(m.group(1)).partition("#")
        path = path.split("?")[0]
        if path in where:
            return f'href="#{where[path]}" data-go="{where[path]}"' + (f' data-at="{html.escape(frag)}"' if frag else "")
        return f'href="{LIVE}{m.group(1)}" target="_blank" rel="noopener"'
    s = re.sub(r'href="(/[^"]*)"', fix, s)
    # News pictures are kept once each and put in place when a page opens, because one photo appears on several pages.
    s = re.sub(r'<noscript><img [^>]*></noscript>', "", s).replace(f'src="{BLANK}" data-late="/media/', 'src="/media/')
    def pic(m):
        t = re.sub(r'\s(?:srcset|sizes)="[^"]*"', "", m.group(0))
        big = re.search(r'srcset="[^"]*?(/media/[^" ]+) \d+w"', m.group(0))
        p = big.group(1) if big else re.search(r'src="(/media/[^"]+)"', t).group(1)
        return re.sub(r'src="/media/[^"]+"', f'src="{BLANK}" data-m="{keep(p)}"', t, count=1)
    s = re.sub(r'<img [^>]*src="/media/[^>]*>', pic, s)
    s = re.sub(r'poster="(/media/[^"]+)"', lambda m: f'data-mp="{keep(m.group(1))}"', s)
    s = re.sub(r'data-src="(/(?:media|tests)/[^"]+\.mp4)"', lambda m: f'data-mv="{keep(m.group(1))}"', s)
    return re.sub(r'src="(/assets/[^"?]+)(?:\?[^"]*)?"', lambda m: f'src="{uri(m.group(1), "image/png" if m.group(1).endswith("png") else "image/jpeg")}"', s)


def main_of(name):
    s = rd(name)
    m = re.search(r'<main[^>]*>([\s\S]*)</main>', s)
    t = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
    return m.group(1), t


# The small script in the head switches on the styles that need JavaScript, such as "Show all briefs".
head_js = "".join(re.findall(r"<script>[^<]*</script>", home[:home.index("</head>")]))
assert "classList.add" in head_js, "the page head changed: update bundle.py"
head_open = home.index("<body")
shell_top = home[home.index(">", head_open) + 1:re.search(r"<main[^>]*>", home).start()]
# The bar on top says it is a draft and opens the pages a reader checks first.
NOTE = f'<aside class="x-rib" aria-label="Preview notice"><b>{html.escape(TITLE)}.</b> Not live. Open: <a style="color:#fff;text-decoration:underline" href="/">Homepage</a>, <a style="color:#fff;text-decoration:underline" href="/today/">all stories and briefs</a>, <a style="color:#fff;text-decoration:underline" href="/next-24-months.html">predictions</a>, <a style="color:#fff;text-decoration:underline" href="/standards.html">standards</a></aside>'
shell_top = re.sub(r'<aside class="x-rib"[\s\S]*?</aside>', "", shell_top)
shell_top = NOTE + shell_top
main_tag = re.search(r"<main[^>]*>", home).group(0)
shell_end = home[home.index("</main>") + 7:home.index("</body>")]
shell_end = re.sub(r"<script[\s\S]*?</script>", "", shell_end)
css = re.sub(r"@font-face\{[^}]*url\([^)]*\.woff2[^}]*\}", "", rd("v54.css"))
day = re.sub(r"url\((/assets/fonts/[^)]+)\)", lambda m: f'url({uri(m.group(1), "font/woff2")})', rd("daily.css"))
tpl = "".join(f'<template data-p="{k}" data-t="{html.escape(main_of(f)[1])}">{links(main_of(f)[0])}</template>' for k, (f, _) in pages.items())
js = lambda f: re.sub(r"</(script)", r"<\\/\1", rd(f))
v54 = js("v54.js").replace("n==='story'?location.pathname:", "n==='story'?window.PATH:")
first_front = "window.front((document.body.dataset.page"
assert "window.PATH" in v54 and first_front in v54, "v54.js changed: update bundle.py"
url_of = {k: us[0] for k, (_, us) in pages.items()}
router = """
(() => {
  const M = document.querySelector('main'), T = {}, URLS = __URLS__, KEY = __KEY__;
  document.querySelectorAll('template[data-p]').forEach(t => { T[t.dataset.p] = t; });
  let now = '';
  // Links the scripts build (search, saved) still carry site addresses, so they are read here too.
  const read = h => { const [p, f] = h.split('#'); return KEY[p.split('?')[0]] ? [KEY[p.split('?')[0]], f] : null; };
  const show = (name, at, top) => {
    if (!T[name]) name = 'home';
    if (name !== now) {
      M.replaceChildren(T[name].content.cloneNode(true)); now = name; document.title = T[name].dataset.t;
      window.PATH = URLS[name];
      document.querySelectorAll('header a, nav a, .bar5 a, #menu a').forEach(a => { a.dataset.go === (a.closest('.bar5') && /^(story-|today)/.test(name) ? 'home' : name) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
      M.querySelectorAll('[data-m]').forEach(i => { i.loading = 'eager'; i.src = MEDIA[i.dataset.m]; });
      M.querySelectorAll('[data-mp]').forEach(v => { v.poster = MEDIA[v.dataset.mp]; v.dataset.src = MEDIA[v.dataset.mv]; });
      window.look(); window.start(); window.front(/^story-/.test(name) ? 'story' : name);
      if (top) scrollTo(0, 0);
    } else if (top && !at) scrollTo(0, 0);
    if (at) { const e = document.getElementById(at); if (e) { const d = e.tagName === 'DETAILS' ? e : e.querySelector('.x-more'); if (d) d.open = true; setTimeout(() => e.scrollIntoView(), 40); } }
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]'); if (!a || e.ctrlKey || e.metaKey) return;
    const h = a.getAttribute('href');
    let to = a.dataset.go ? [a.dataset.go, a.dataset.at] : h.startsWith('/') ? read(h) : null;
    if (!to && h.startsWith('/')) { e.preventDefault(); window.open('https://kunalai.in' + h, '_blank', 'noopener'); return; }
    if (!to && h.startsWith('#')) { e.preventDefault(); if (h === '#main') { M.tabIndex = -1; M.focus(); } else show(now, h.slice(1)); return; }
    if (!to) return;
    e.preventDefault(); try { history.pushState(null, '', '#' + to[0]); } catch (x) { /* the page still changes */ }
    show(to[0], to[1], true);
  });
  addEventListener('popstate', () => show(location.hash.slice(1) || 'home', null, true));
  show(location.hash.slice(1) || 'home');
})();"""
router = router.replace("__URLS__", json.dumps(url_of)).replace("__KEY__", json.dumps(where))
v54 = v54.replace("\nstart();\n", "\n", 1).replace(first_front, "0&&" + first_front)
doc = f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><title>{html.escape(TITLE)}</title>
<meta name="claude:search" content="A working preview of a news website about AI: a daily lead story, six stories, briefs, a scoreboard of dated predictions, standards and conversations. The reader taps between pages, filters by interest, saves stories and searches. White, black type and one green. News homepage, website mock-up.">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><meta name="color-scheme" content="light">
<style>{css}
{day}</style>{head_js}</head>
<body data-page="index">{links(shell_top)}{main_tag}</main>{links(shell_end)}{tpl}
<script>window.IX={json.dumps([{**{k: v for k, v in x.items() if k != "i"}, **({"m": keep(x["i"])} if x.get("i") else {})} for x in ix], ensure_ascii=False).replace("</", "<" + chr(92) + "/")};window.ONEFILE=1;const MEDIA={json.dumps(list(MEDIA.values()))};</script>
<script>{v54}</script><script>{js("daily.js")}</script><script>{router}</script></body></html>"""
OUT.write_text(doc, encoding="utf-8")
print(OUT.name, round(len(doc.encode()) / 1024), "KB", len(pages), "pages")
