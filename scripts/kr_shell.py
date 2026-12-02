#!/usr/bin/env python3
"""Shared site shell (December 2026 editorial refresh).

One header, one footer, one font link and one stylesheet (kai-refresh.css)
for every page. Idempotent: running it twice changes nothing.

  python scripts/kr_shell.py            apply to every page in the repo
  from kr_shell import apply_shell      used by the page generators
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_VERSION = "20261208a"

FONT_HREF = ("https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,400;0,700;1,400"
             "&family=Noto+Serif+Display:ital,wght@0,500;1,500&display=swap")
HEAD_BLOCK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="' + FONT_HREF + '">'
    '<link rel="stylesheet" href="/kai-refresh.css?v=' + CSS_VERSION + '"><!--KR-->'
)

NAV = [
    ("Explore", "/explore.html", "explore"),
    ("Collections", "/collections.html", "collections"),
    ("Learn", "/learn/", "learn"),
    ("Brain Gym", "/brain-gym/", "braingym"),
    ("\u2661 Saved", "/favourites.html", "saved"),
    ("About", "/about.html", "about"),
]
MORE = [
    ("Today", "/today/"), ("The Check", "/check/"), ("Your job", "/jobs/"),
    ("Newsletter", "/newsletter/"), ("The Human Line", "/human-line/"),
]


def kind_of(rel):
    if rel == "index.html":
        return "home"
    if rel == "learn/index.html":
        return "learn"
    if rel == "about.html":
        return "about"
    if rel == "the-human-line/index.html":
        return None
    if "/" not in rel or rel.startswith("kai/"):
        if rel.startswith(("prompt-", "collection-", "kai/")) or rel in (
                "explore.html", "collections.html", "favourites.html", "products.html"):
            return "lib"
    return "guide"


def active_of(rel):
    if rel.startswith(("explore.html", "prompt-", "kai/")):
        return "explore"
    if rel.startswith(("collections.html", "collection-")):
        return "collections"
    if rel.startswith("brain-gym/"):
        return "braingym"
    if rel.startswith("learn/"):
        return "learn"
    if rel.startswith("favourites.html"):
        return "saved"
    if rel in ("about.html", "about/index.html"):
        return "about"
    return ""


def nav_html(active):
    out = []
    for label, href, key in NAV:
        cur = ' aria-current="page"' if key == active else ""
        out.append('<a href="%s"%s>%s</a>' % (href, cur, label))
    return '<nav class="kn-nav" aria-label="Main">' + "".join(out) + "</nav>"


def search_html(mode, placeholder):
    ph = placeholder.replace('"', "&quot;")
    if mode == "js":
        return ('<form class="kn-search" id="searchForm" role="search"><input id="q" aria-label="Find prompts" '
                'placeholder="%s"><button aria-label="Search">\u2192</button></form>' % ph)
    return ('<form class="kn-search" action="/explore.html" role="search"><input name="q" aria-label="Find prompts" '
            'placeholder="%s"><button aria-label="Search">\u2192</button></form>' % ph)


def header_html(active, search=""):
    return ('<header class="kn-header"><div class="kn-bar"><a class="kn-brand" href="/">kunalai<b>.</b>in</a>'
            + search + nav_html(active) + "</div></header>")


def footer_html():
    main = "".join('<a href="%s">%s</a>' % (h, l) for l, h, _ in NAV)
    more = "".join('<a href="%s">%s</a>' % (h, l) for l, h in MORE)
    return ('<footer class="kn-footer"><div class="kn-foot">'
            '<span class="kn-copy">\u00a9 2026 kunalai.in</span>'
            '<nav aria-label="Footer">' + main + '</nav>'
            '<nav class="kn-more" aria-label="More from Kunal">' + more
            + '<a href="/privacy.html">Privacy</a></nav></div></footer>')


def guide_more_html():
    more = "".join('<a href="%s">%s</a>' % (h, l) for l, h in MORE)
    return ('<nav class="kn-guide-more" aria-label="More from Kunal"><div class="kn-foot">' + more
            + '<a href="/explore.html">Prompt library</a></div></nav><!--KRMORE-->')


def head_inject(page, kind):
    if "<!--KR-->" in page:
        return page
    # drop the old font families (Plus Jakarta Sans, Inter, Newsreader, JetBrains Mono)
    page = re.sub(r'<link href="https://fonts\.bunny\.net/[^"]*" rel="stylesheet"\s*/?>', "", page)
    # Pages that draw text on a canvas (share cards, the Learn scenes) still need the old faces for that drawing.
    canvas_fonts = re.search(r"\.font\s*=\s*['\"`][^'\"`]*(?:Newsreader|Inter)", page) or "drawCard" in page
    if not canvas_fonts:
        page = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?family=Inter[^"]*" rel="stylesheet"\s*/?>', "", page)
        page = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com"\s*/?>\s*<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin\s*/?>\s*', "", page)
    page = page.replace("</head>", HEAD_BLOCK + "</head>", 1)
    page = re.sub(r"<html\b([^>]*)>", lambda m: "<html%s data-kr=\"%s\">" % (m.group(1), kind) if "data-kr" not in m.group(1) else m.group(0), page, count=1)
    return page


def apply_shell(page, rel):
    """Return page with the shared head, header and footer. rel is the repo path."""
    kind = kind_of(rel)
    if kind is None:
        return page
    if "<!--KR-->" in page:
        return _page_specific(refresh_nav(page, rel), rel)
    active = active_of(rel)
    page = head_inject(page, kind)
    if kind in ("home", "lib"):
        m = re.search(r'<header>[\s\S]*?</header>', page)
        if not m:
            raise SystemExit("no header in " + rel)
        old = m.group(0)
        ph = re.search(r'placeholder="([^"]*)"', old)
        ph = ph.group(1) if ph else "Find prompts for anything\u2026"
        mode = "js" if 'id="searchForm"' in old else "plain"
        search = search_html(mode, ph)
        if kind == "lib" and rel == "explore.html":
            search = ""  # search sits beside the page title instead (see explore_restructure)
        page = page.replace(old, header_html(active, search), 1)
        f = re.search(r'<footer>[\s\S]*?</footer>', page)
        if not f:
            raise SystemExit("no footer in " + rel)
        page = page.replace(f.group(0), footer_html(), 1)
    elif kind == "about":
        m = re.search(r'<header class="site">[\s\S]*?</header>', page)
        f = re.search(r'<footer class="site">[\s\S]*?</footer>', page)
        if not (m and f):
            raise SystemExit("about shell not found")
        ph = re.search(r'placeholder="([^"]*)"', m.group(0))
        page = page.replace(m.group(0), header_html(active, search_html("plain", ph.group(1) if ph else "Find prompts for anything\u2026")), 1)
        page = page.replace(f.group(0), footer_html(), 1)
    elif kind == "guide":
        m = re.search(r'<header class="(?:s6|hd)">[\s\S]*?</header>', page)
        if m:
            page = page.replace(m.group(0), header_html(active), 1)
        f = re.search(r'<footer class="(?:s103|ft)">', page)
        if f:
            page = page.replace(f.group(0), guide_more_html() + f.group(0), 1)
    elif kind == "learn":
        page = page.replace('<body>\n<header class="top">', '<body>\n' + header_html(active) + '<header class="top">', 1)
        if "kn-header" not in page:
            raise SystemExit("learn header anchor not found")
        page = page.replace('<main id="app"></main>', '<main id="app"></main>' + guide_more_html(), 1)
    return _page_specific(page, rel)


def refresh_nav(page, rel):
    """Pages already carrying the shell get the current NAV (main nav and footer), so a new entry reaches every page."""
    page = re.sub(r'<nav class="kn-nav" aria-label="Main">.*?</nav>', lambda m: nav_html(active_of(rel)), page, count=1)
    page = re.sub(r'<footer class="kn-footer">.*?</footer>', lambda m: footer_html(), page, count=1, flags=re.S)
    page = re.sub(r'/kai-refresh\.css\?v=[0-9a-z]+', '/kai-refresh.css?v=' + CSS_VERSION, page)
    return page


def _page_specific(page, rel):
    if rel == "explore.html":
        page = explore_restructure(page)
    elif rel == "collections.html":
        page = collections_restructure(page)
    return page


def explore_restructure(page):
    """Explore: title, search and category chips lead. Seasonal ideas sit below the controls."""
    if "kr-top" in page:
        return page
    m = re.search(r'<div class="wrap" style="padding-top:30px"><h1>([^<]*)</h1>(<div class="month-strip" id="monthStrip">[\s\S]*?</div></div>)</div>(<div class="cats-wrap">[\s\S]*?</div></div>)<div class="wrap"><div id="meta"', page)
    if not m:
        raise SystemExit("explore structure not recognised")
    title, strip, cats = m.group(1), m.group(2), m.group(3)
    search = search_html("js", "Find prompts for anything\u2026")
    new = ('<div class="wrap kr-top"><h1>' + title + '</h1>' + search + '</div>' + cats
           + '<div class="wrap">' + strip + '</div><div class="wrap kr-results"><div id="meta"')
    return page.replace(m.group(0), new, 1)


def collections_restructure(page):
    """Collections: featured collections first, the main category list after, in two labelled groups."""
    if "kr-featured" in page:
        return page
    a = page.find('<div class="collection-grid"><a href="collection-0.html">')
    marker = "<!-- KAI-COLLECTIONS -->"
    b = page.find(marker)
    e = page.find("</div></main>", a)
    if min(a, b, e) < 0:
        raise SystemExit("collections grid not recognised")
    featured = page[a + len('<div class="collection-grid">'):b]
    taxonomy = page[b:e]
    new = ('<section class="kr-featured"><h2>Featured collections</h2><div class="collection-grid">' + featured
           + '</div></section><section class="kr-taxonomy"><h2>Browse by category</h2><div class="collection-grid">' + taxonomy
           + '</div></section></main>')
    return page[:a] + new + page[e + len("</div></main>"):]


def all_pages():
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", "node_modules/")):
            continue
        yield p, rel


def main():
    changed = 0
    for p, rel in all_pages():
        s = p.read_text(encoding="utf-8")
        t = apply_shell(s, rel)
        if t != s:
            p.write_text(t, encoding="utf-8")
            changed += 1
    print("pages updated:", changed)


if __name__ == "__main__":
    sys.exit(main())
