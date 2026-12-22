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
CSS_VERSION = "20261222e"
JS_VERSION = "20261222e"

FONT_HREF = "/assets/fonts/kai-fonts.css"
# Discoverable by answer engines. llms-full.txt is the Markdown-length mirror.
AI_LINKS = (
    '<link rel="author" href="https://kunalai.in/about/">'
    '<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">'
    '<link rel="alternate" type="text/markdown" href="/llms-full.txt" title="Full site text">'
    '<meta property="og:updated_time" content="2026-12-18">'
)
HEAD_BLOCK = (
    '<link rel="preload" href="/assets/fonts/f1.woff2" as="font" type="font/woff2" crossorigin>'
    '<link rel="preload" href="/assets/fonts/f10.woff2" as="font" type="font/woff2" crossorigin>'
    '<link rel="stylesheet" href="' + FONT_HREF + '">'
    '<link rel="stylesheet" href="/kai-refresh.css?v=' + CSS_VERSION + '">'
    + AI_LINKS + '<!--KR-->'
    '<script defer src="/kai-analytics.js?v=' + JS_VERSION + '"></script>'
    '<script defer src="/vendor/motion.js?v=' + JS_VERSION + '"></script>'
    '<script defer src="/vendor/lenis.min.js?v=' + JS_VERSION + '"></script>'
    '<script defer src="/kai-alive.js?v=' + JS_VERSION + '"></script>'
)

NAV = [
    ("Tools", "/built/", "built"),
    ("Prompts", "/explore.html", "explore"),
    ("Learn", "/learn/", "learn"),
    ("Newsletter", "/what-the-ai/", "news"),
    ("About", "/about/", "about"),
]
MORE = [
    ("The Human Line", "/human-line/"), ("The Check", "/check/"), ("Brain Gym", "/brain-gym/"),
    ("Prompt Packs", "/prompt-packs/"), ("Saved prompts", "/favourites.html"), ("Today", "/today/"), ("Your job", "/jobs/"),
]

# Pages that already show this item as a card, section or primary CTA.
# Do not also list it in the "More from Kunal" strip or the footer.
_HUMAN_LINE_ON_PAGE = {
    "index.html", "built/index.html", "about.html", "about/index.html",
    "human-line/index.html", "check/index.html",
}
_CHECK_ON_PAGE = {
    "index.html", "built/index.html", "about/index.html", "check/index.html",
    "human-line/index.html",  # page already has a Check CTA
}
_PACKS_ON_PAGE = {
    "index.html", "prompt-packs/index.html", "explore.html",
}

GUIDE_LEGAL_RE = re.compile(
    r'<span><a class="foot" href="/about/">About</a> (?:·|&middot;) '
    r'(?:<a class="foot" href="/human-line/">The Human Line</a> (?:·|&middot;) )?'
    r'<a class="foot" href="/explore/">(?:Explore|Field guide)</a> (?:·|&middot;) '
    r'<a class="foot" href="/privacy.html">Privacy</a> (?:·|&middot;) '
    r'<a class="foot" href="#" data-cookie-settings>Cookie settings</a> (?:·|&middot;) Made in Mumbai</span>'
)


def kind_of(rel):
    if rel == "index.html":
        return "home"
    if rel == "learn/index.html":
        return "learn"
    if rel == "about.html":
        return "about"
    if rel == "built/index.html":
        return "built"
    if rel == "prompt-packs/index.html":
        return "lib"
    if rel in ("the-human-line/index.html", "collections.html", "collections/index.html"):
        return None
    if "/" not in rel or rel.startswith("kai/"):
        if rel.startswith(("prompt-", "collection-", "kai/")) or rel in (
                "explore.html", "prompt-packs/index.html", "favourites.html", "products.html"):
            return "lib"
    return "guide"


def active_of(rel):
    if rel.startswith(("prompt-packs/", "collection-", "explore.html", "prompt-", "kai/", "favourites.html")):
        return "explore"
    if rel.startswith(("built/", "brain-gym/", "check/", "jobs/", "family-cookbook/", "work-wrapped/")):
        return "built"
    if rel.startswith("learn/"):
        return "learn"
    if rel.startswith(("what-the-ai/", "newsletter/")):
        return "news"
    if rel in ("about.html", "about/index.html"):
        return "about"
    return ""


# Mobile header: logo and one Menu button (a disclosure). Desktop hides the button and shows the nav.
MENU_BTN = '<button class="kn-menu" type="button" aria-expanded="false" aria-controls="kn-nav">Menu</button>'
NAV_RE = r'(?:<button class="kn-menu"[^>]*>[^<]*</button>)?<nav class="kn-nav"[^>]*aria-label="Main">.*?</nav>'


def nav_html(active):
    out = []
    for label, href, key in NAV:
        cur = ' aria-current="page"' if key == active else ""
        out.append('<a href="%s"%s>%s</a>' % (href, cur, label))
    return MENU_BTN + '<nav class="kn-nav" id="kn-nav" aria-label="Main">' + "".join(out) + "</nav>"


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


def page_hrefs(rel):
    """URL paths that count as 'this page' for omitting a self-link."""
    rel = (rel or "").strip("/")
    if not rel:
        return {"/", "/index.html"}
    hrefs = {"/" + rel}
    if rel.endswith("/index.html"):
        folder = "/" + rel[: -len("index.html")]
        hrefs.add(folder)
        hrefs.add(folder.rstrip("/") or "/")
    elif rel.endswith(".html"):
        hrefs.add("/" + rel)
        hrefs.add("/" + rel[: -len(".html")] + "/")
        if rel == "index.html":
            hrefs.add("/")
    return hrefs


def more_items(rel=""):
    """Directory links for the footer / guide-more strip, minus repeats on this page."""
    self = page_hrefs(rel)
    out = []
    for label, href in MORE:
        if href in self:
            continue
        if label == "The Human Line" and rel in _HUMAN_LINE_ON_PAGE:
            continue
        if label == "The Check" and rel in _CHECK_ON_PAGE:
            continue
        if label == "Prompt Packs" and rel in _PACKS_ON_PAGE:
            continue
        out.append((label, href))
    return out


def footer_html(rel=""):
    main = "".join('<a href="%s">%s</a>' % (h, l) for l, h, _ in NAV)
    more = "".join('<a href="%s">%s</a>' % (h, l) for l, h in more_items(rel))
    return ('<footer class="kn-footer"><div class="kn-foot">'
            '<span class="kn-copy">\u00a9 2026 kunalai.in</span>'
            '<nav aria-label="Footer">' + main + '</nav>'
            '<nav class="kn-more" aria-label="More from Kunal">' + more
            + '<a href="/privacy.html">Privacy</a></nav></div></footer>')


def guide_more_html(rel=""):
    # Prompt library is already the main-nav "Explore" link, so it is not repeated here.
    more = "".join('<a href="%s">%s</a>' % (h, l) for l, h in more_items(rel))
    return ('<nav class="kn-guide-more" aria-label="More from Kunal"><div class="kn-foot">' + more
            + '</div></nav><!--KRMORE-->')


def guide_legal_span(rel=""):
    """Plain legal links for guide-page footers (s103 / ft). No Human Line (that lives in guide-more).
    /explore/ is the field guide, not the prompt library, so it is labelled Field guide."""
    parts = ['<a class="foot" href="/about/">About</a>']
    if not (rel or "").startswith("explore/"):
        parts.append('<a class="foot" href="/explore/">Field guide</a>')
    parts += [
        '<a class="foot" href="/privacy.html">Privacy</a>',
        '<a class="foot" href="#" data-cookie-settings>Cookie settings</a>',
    ]
    return "<span>" + " · ".join(parts) + " · Made in Mumbai</span>"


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
        return _page_specific(refresh_shared(refresh_nav(page, rel), rel), rel)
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
        page = page.replace(f.group(0), footer_html(rel), 1)
    elif kind == "about":
        m = re.search(r'<header class="site">[\s\S]*?</header>', page)
        f = re.search(r'<footer class="site">[\s\S]*?</footer>', page)
        if not (m and f):
            raise SystemExit("about shell not found")
        ph = re.search(r'placeholder="([^"]*)"', m.group(0))
        page = page.replace(m.group(0), header_html(active, search_html("plain", ph.group(1) if ph else "Find prompts for anything\u2026")), 1)
        page = page.replace(f.group(0), footer_html(rel), 1)
    elif kind == "guide":
        m = re.search(r'<header class="(?:s6|hd)">[\s\S]*?</header>', page)
        if m:
            page = page.replace(m.group(0), header_html(active), 1)
        f = re.search(r'<footer class="(?:s103|ft)">', page)
        if f:
            page = page.replace(f.group(0), guide_more_html(rel) + f.group(0), 1)
    elif kind == "learn":
        page = page.replace('<body>\n<header class="top">', '<body>\n' + header_html(active) + '<header class="top">', 1)
        if "kn-header" not in page:
            raise SystemExit("learn header anchor not found")
        page = page.replace('<main id="app"></main>', '<main id="app"></main>' + guide_more_html(rel), 1)
    return _page_specific(refresh_shared(page, rel), rel)


def refresh_nav(page, rel):
    """Pages already carrying the shell get the current NAV (main nav and footer), so a new entry reaches every page."""
    page = re.sub(NAV_RE, lambda m: nav_html(active_of(rel)), page, count=1)
    page = re.sub(r'<footer class="kn-footer">.*?</footer>', lambda m: footer_html(rel), page, count=1, flags=re.S)
    page = re.sub(r'/kai-refresh\.css\?v=[0-9a-z]+', '/kai-refresh.css?v=' + CSS_VERSION, page)
    return page


# Pages that carry the "Was this useful?" block: repo path -> (slug, title)
FEEDBACK = {
    "brain-gym/index.html": ("brain-gym", "The 10-Minute Brain Gym"),
    "learn/think-like-buffett/index.html": ("think-like-buffett", "Think like Buffett: The Buffett Check"),
    "learn/price-of-laziness/index.html": ("price-of-laziness", "The Price of Laziness"),
    "learn/plan-a-kids-video-journey/index.html": ("curious-kid", "Raise a Curious Kid with AI"),
    "learn/mental-maths/index.html": ("mental-maths", "Is AI making you a better parent?"),
    "learn/mental-maths/play/index.html": ("mental-maths-playground", "Mental Maths Playground"),
    "learn/index.html": ("learn-by-doing", "Learn by doing"),
    "check/index.html": ("human-line-check", "The Human Line Check"),
    "jobs/index.html": ("jobs", "Will your job exist?"),
}


def feedback_html(slug, title):
    t = title.replace('"', "&quot;")
    return (
        '<section class="kr-fb" data-kr-feedback="%(s)s" data-title="%(t)s" aria-labelledby="kr-fb-h"><div class="kr-fb-in">'
        '<div class="kr-fb-q"><h2 id="kr-fb-h">Was this useful?</h2>'
        '<div class="kr-fb-btns" role="group" aria-label="Rate this tool">'
        '<button type="button" data-fb="yes" aria-pressed="false">Yes, useful</button>'
        '<button type="button" data-fb="no" aria-pressed="false">Not yet</button></div></div>'
        '<form class="kr-fb-form" novalidate><label for="kr-fb-t">Tell me what to build next</label>'
        '<div class="kr-fb-row"><textarea id="kr-fb-t" maxlength="600" rows="2" '
        'placeholder="One line is plenty. What should I build or fix next?"></textarea>'
        '<button type="submit" class="kr-fb-send" data-fb-send>Send</button></div>'
        '<input type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">'
        '<p class="kr-fb-note"><span><span data-fb-count>600</span> characters left.</span> '
        'No sign-up and no email address needed. Your note is emailed to me. Please leave out personal details.</p>'
        '<p class="kr-fb-status" role="status" aria-live="polite" data-fb-status></p></form></div></section>'
        '<script defer src="/kai-feedback.js?v=' + JS_VERSION + '"></script><!--KRFB-->'
    ) % {"s": slug, "t": t}


def ensure_ai_links(page):
    """Answer engines look for llms.txt from the document head, not only from robots.txt."""
    if 'href="/llms.txt"' in page:
        return page
    if "<!--KR-->" in page:
        return page.replace("<!--KR-->", AI_LINKS + "<!--KR-->", 1)
    return page


def refresh_shared(page, rel):
    """Idempotent upgrades for pages that already carry the shell: css version, analytics script,
    the footer link lists and the feedback block."""
    if "<!--KR-->" not in page:
        return page
    page = ensure_ai_links(page)
    page = re.sub(r"/kai-refresh\.css\?v=[0-9a-z]+", "/kai-refresh.css?v=" + CSS_VERSION, page)
    page = re.sub(
        r'<link rel="preconnect" href="https://fonts\.googleapis\.com"\s*/?>\s*'
        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin\s*/?>\s*'
        r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]+"\s*/?>',
        '<link rel="stylesheet" href="' + FONT_HREF + '">',
        page,
    )
    page = re.sub(
        r'<link[^>]+href="https://fonts\.googleapis\.com/css2\?[^"]+"[^>]*>',
        '<link rel="stylesheet" href="' + FONT_HREF + '">',
        page,
    )
    page = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com"\s*/?>\s*', '', page)
    page = re.sub(r'<link rel="preconnect" href="https://fonts\.gstatic\.com"\s+crossorigin\s*/?>\s*', '', page)
    preload = (
        '<link rel="preload" href="/assets/fonts/f1.woff2" as="font" type="font/woff2" crossorigin>'
        '<link rel="preload" href="/assets/fonts/f10.woff2" as="font" type="font/woff2" crossorigin>'
    )
    if '/assets/fonts/f1.woff2' not in page:
        page = page.replace('<link rel="stylesheet" href="' + FONT_HREF + '">', preload + '<link rel="stylesheet" href="' + FONT_HREF + '">', 1)
    if FONT_HREF not in page:
        page = page.replace("<!--KR-->", '<link rel="stylesheet" href="' + FONT_HREF + '"><!--KR-->', 1)
    if "/kai-analytics.js" not in page:
        page = page.replace("<!--KR-->", "<!--KR--><script defer src=\"/kai-analytics.js?v=" + JS_VERSION + "\"></script>", 1)
    page = re.sub(r"/kai-analytics\.js\?v=[0-9a-z]+", "/kai-analytics.js?v=" + JS_VERSION, page)
    alive = (
        '<script defer src="/vendor/motion.js?v=' + JS_VERSION + '"></script>'
        '<script defer src="/vendor/lenis.min.js?v=' + JS_VERSION + '"></script>'
        '<script defer src="/kai-alive.js?v=' + JS_VERSION + '"></script>'
    )
    if "/kai-alive.js" not in page:
        page = page.replace("<!--KR-->", "<!--KR-->" + alive, 1)
    else:
        page = re.sub(r"/vendor/motion\.js\?v=[0-9a-z]+", "/vendor/motion.js?v=" + JS_VERSION, page)
        page = re.sub(r"/vendor/lenis\.min\.js\?v=[0-9a-z]+", "/vendor/lenis.min.js?v=" + JS_VERSION, page)
        page = re.sub(r"/kai-alive\.js\?v=[0-9a-z]+", "/kai-alive.js?v=" + JS_VERSION, page)
    page = re.sub(r'<footer class="kn-footer">[\s\S]*?</footer>', lambda m: footer_html(rel), page)
    page = re.sub(r'<nav class="kn-guide-more"[\s\S]*?</nav><!--KRMORE-->', lambda m: guide_more_html(rel), page)
    page = GUIDE_LEGAL_RE.sub(lambda m: guide_legal_span(rel), page)
    if rel in FEEDBACK and "<!--KRFB-->" not in page:
        block = feedback_html(*FEEDBACK[rel])
        anchor = '<nav class="kn-guide-more"' if '<nav class="kn-guide-more"' in page else '<footer class="kn-footer">'
        if anchor not in page:
            raise SystemExit("no feedback anchor in " + rel)
        page = page.replace(anchor, block + anchor, 1)
    elif rel in FEEDBACK:
        page = re.sub(r"/kai-feedback\.js\?v=[0-9a-z]+", "/kai-feedback.js?v=" + JS_VERSION, page)
    return page


def _page_specific(page, rel):
    if rel == "explore.html":
        page = explore_restructure(page)
    elif rel == "prompt-packs/index.html":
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
    """Prompt Packs: featured packs first, the main category list after, in two labelled groups."""
    if "kr-featured" in page:
        return page
    a = page.find('<div class="collection-grid"><a href="/collection-0.html">')
    marker = "<!-- KAI-COLLECTIONS -->"
    b = page.find(marker)
    e = page.find("</div></main>", a)
    if min(a, b, e) < 0:
        raise SystemExit("collections grid not recognised")
    featured = page[a + len('<div class="collection-grid">'):b]
    taxonomy = page[b:e]
    new = ('<section class="kr-featured"><h2>Featured prompt packs</h2><div class="collection-grid">' + featured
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
