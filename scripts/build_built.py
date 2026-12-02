#!/usr/bin/env python3
"""Build the "Things I've built" page and the home Featured tools strip and newsletter block.

Source of truth: data/built.json (only live, verified items).
  - items with a "rank" (1 to 10) form the home strip, in rank order
  - every item appears on /built/

  python scripts/build_built.py

Writes built/index.html and rewrites the blocks between the markers in index.html:
  <!--KR-TOOLS-->...<!--/KR-TOOLS-->   and   <!--KR-NEWS-->...<!--/KR-NEWS-->
The first run also swaps out the single Brain Gym band that used to sit there.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kr_shell  # noqa: E402

E = lambda s: html.escape(s, quote=True)  # noqa: E731
TONES = {  # bg, ink, accent, bar colour on white cards
    "yellow": ("#FDD63D", "#12214A", "#E7692E", "#FDD63D"),
    "orange": ("#E7692E", "#FFFFFF", "#FDD63D", "#E7692E"),
    "navy": ("#12214A", "#FDD63D", "#E7692E", "#12214A"),
    "green": ("#285B46", "#F8F6F0", "#FDD63D", "#285B46"),
    "sand": ("#F1EEE5", "#285B46", "#E7692E", "#CFC8B0"),
}


def motif(kind, tone):
    bg, ink, acc, _ = TONES[tone]
    o = ['<svg viewBox="0 0 300 132" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
         '<rect width="300" height="132" fill="%s"/>' % bg]
    if kind == "bars":
        for i, (h, c) in enumerate([(52, acc), (104, ink), (72, acc), (92, ink), (40, acc)]):
            o.append('<rect x="%d" y="%d" width="26" height="%d" rx="6" fill="%s"/>' % (118 + i * 34, 132 - h - 14, h, c))
    elif kind == "rings":
        for r, c in [(86, ink), (62, acc), (38, ink), (16, acc)]:
            o.append('<circle cx="226" cy="66" r="%d" fill="none" stroke="%s" stroke-width="7"/>' % (r, c))
    elif kind == "dots":
        for x in range(8):
            for y in range(4):
                c = acc if (x * 3 + y * 5) % 7 == 0 else ink
                o.append('<circle cx="%d" cy="%d" r="%d" fill="%s" opacity="%s"/>' % (110 + x * 25, 24 + y * 27, 6, c, "1" if c == acc else ".55"))
    elif kind == "wave":
        for i, c in enumerate([ink, acc, ink]):
            y = 44 + i * 26
            o.append('<path d="M96 %d q 26 -30 52 0 t 52 0 t 52 0" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" opacity="%s"/>' % (y, c, "1" if c == acc else ".6"))
    elif kind == "grid":
        for x in range(4):
            for y in range(2):
                filled = (x + y * 2) % 3 == 0
                o.append('<rect x="%d" y="%d" width="40" height="40" rx="9" fill="%s" opacity="%s"/>' % (112 + x * 46, 22 + y * 50, acc if filled else ink, "1" if filled else ".5"))
    o.append("</svg>")
    return "".join(o)


def ext(it):
    return ' target="_blank" rel="noopener"' if it.get("external") else ""


def strip_html(data):
    items = sorted([i for i in data["items"] if i.get("rank")], key=lambda i: i["rank"])
    n = len(items)
    if n < 5:
        raise SystemExit("featured strip needs at least 5 ranked items, got %d" % n)
    cards = []
    for i, it in enumerate(items, start=1):
        bar = TONES[it["tone"]][3]
        new = '<span class="kr-tool-new">%s</span>' % E(it["badge"]) if it.get("badge") else ""
        cards.append(
            '<li><a class="kr-tool" href="%s"%s data-kr-ev="featured_click" data-item="%s" style="--tb:%s">'
            '<span class="kr-tool-top"><span class="kr-tool-n">%02d</span><span class="kr-tool-tag">%s</span>%s</span>'
            '<strong>%s</strong><span class="kr-tool-d">%s</span><span class="kr-tool-go">%s <i aria-hidden="true">\u2192</i></span></a></li>'
            % (E(it["href"]), ext(it), E(it["id"]), bar, i, E(it["tag"]), new, E(it["title"]), E(it["benefit"]), E(it["cta"])))
    shown = 5 if n > 5 else n
    foot = (
        '<div class="kr-tools-foot"><p class="kr-tools-count">'
        '<span class="n-closed-wide">Showing %d of %d</span>'
        '<span class="n-closed-narrow">Swipe to see all %d</span>'
        '<span class="n-open">Showing all %d</span></p>'
        '<button type="button" class="kr-tools-toggle" id="kr-tools-toggle" '
        'aria-expanded="false" aria-controls="kr-tools-track">Show all %d</button></div>'
        % (shown, n, n, n, n)
    )
    script = (
        '<script>(function(){var s=document.querySelector(".kr-tools");if(!s)return;'
        'var t=s.querySelector(".kr-tools-track"),b=s.querySelector(".kr-tools-toggle");'
        'b.addEventListener("click",function(){var o=s.getAttribute("data-open")!=="true";'
        's.setAttribute("data-open",o?"true":"false");b.setAttribute("aria-expanded",o?"true":"false");'
        'b.textContent=o?"Show fewer":"Show all %d";if(!o)t.scrollLeft=0;'
        'if(window.kaiTrack)window.kaiTrack("featured_toggle",{item:o?"expand":"collapse"})});'
        '[].forEach.call(s.querySelectorAll(".kr-arrow"),function(a){a.addEventListener("click",function(){'
        'var w=t.querySelector("li").getBoundingClientRect().width+16;'
        't.scrollBy({left:w*Number(a.getAttribute("data-dir"))*(window.innerWidth>900?3:1),behavior:"smooth"})})});'
        '})();</script>' % n
    )
    return (
        '<!--KR-TOOLS--><section class="wrap kr-tools" aria-labelledby="kr-tools-h" data-open="false">'
        '<div class="kr-tools-head"><div><p class="kr-eyebrow">Free tools and prompts</p>'
        '<h2 id="kr-tools-h">Things I\'ve built, ready to use.</h2></div>'
        '<div class="kr-tools-ctl"><a class="kr-tools-all" href="/built/" data-kr-ev="featured_click" data-item="see-all">See everything I\'ve built \u2192</a>'
        '<span class="kr-tools-arrows"><button type="button" class="kr-arrow" data-dir="-1" aria-label="Scroll tools left">\u2190</button>'
        '<button type="button" class="kr-arrow" data-dir="1" aria-label="Scroll tools right">\u2192</button></span></div></div>'
        '<div class="kr-tools-view"><ul class="kr-tools-track" id="kr-tools-track" role="list" tabindex="0" aria-label="Featured tools. Scroll sideways for more.">'
        + "".join(cards) +
        '</ul></div>' + foot + script + '</section><!--/KR-TOOLS-->'
    )


def news_html(data):
    url = data["newsletter_url"]
    return (
        '<!--KR-NEWS--><section class="wrap kr-news" aria-labelledby="kr-news-h"><div class="kr-news-in">'
        '<div class="kr-news-copy"><p class="kr-news-eyebrow">The newsletter \u00b7 Every Saturday</p>'
        '<h2 id="kr-news-h">What the AI!?</h2>'
        '<p class="kr-news-line">Think, Learn, Do, every Saturday.</p>'
        '<p class="kr-news-p">A weekly note that explains AI for non-technical managers: one task, one verdict on where the line sits, one tested tool and one thing to try on Monday.</p>'
        '<div class="kr-news-cta"><a class="kr-news-btn" href="%s" target="_blank" rel="noopener" data-kr-ev="newsletter_click" data-item="home-follow">Follow on LinkedIn</a>'
        '<a class="kr-news-link" href="/newsletter/" data-kr-ev="newsletter_click" data-item="home-archive">Read past issues \u2192</a></div></div>'
        '<ol class="kr-news-tdd" aria-label="Think, Learn, Do"><li><b>Think</b><span>Where does the line sit?</span></li>'
        '<li><b>Learn</b><span>One tested tool.</span></li><li><b>Do</b><span>One thing to try on Monday.</span></li></ol>'
        '</div></section><!--/KR-NEWS-->' % E(url)
    )


def built_page(data):
    items = data["items"]
    url = "https://kunalai.in/built/"
    title = "Things I've built: free AI tools, prompts and a newsletter by Kunal Mukherjee"
    desc = ("Everything Kunal Mukherjee has built: the 10-Minute Brain Gym, The Buffett Check, the Human Line Check, "
            "Learn by doing, the prompt library, the What the AI!? newsletter and more. Free to use, no sign-up.")
    groups = []
    for g in data["groups"]:
        rows = [i for i in items if i["group"] == g["id"]]
        if not rows:
            continue
        blocks = []
        for it in rows:
            tone = it["tone"]
            badge = '<span class="kr-b-badge">%s</span>' % E(it["badge"]) if it.get("badge") else ""
            arrow = "\u2197" if it.get("external") else "\u2192"
            blocks.append(
                '<li><a class="kr-b" href="%s"%s data-kr-ev="built_click" data-item="%s">'
                '<span class="kr-b-art">%s<span class="kr-b-tag">%s</span>%s</span>'
                '<span class="kr-b-body"><span class="kr-b-kind">%s</span><strong>%s</strong><span class="kr-b-d">%s</span>'
                '<span class="kr-b-go">%s <i aria-hidden="true">%s</i></span></span></a></li>'
                % (E(it["href"]), ext(it), E(it["id"]), motif(it["motif"], tone), E(it["tag"]), badge,
                   E(it["kind"]), E(it["title"]), E(it["benefit"]), E(it["cta"]), arrow))
        groups.append('<section class="kr-b-group" aria-labelledby="kr-g-%s"><div class="kr-b-gh"><h2 id="kr-g-%s">%s</h2><p>%s</p></div><ul class="kr-b-grid" role="list">%s</ul></section>'
                      % (g["id"], g["id"], E(g["title"]), E(g["blurb"]), "".join(blocks)))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en-IN",
         "isPartOf": {"@id": "https://kunalai.in/#site"}, "author": {"@id": "https://kunalai.in/#kunal"},
         "mainEntity": {"@id": url + "#list"}, "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "ItemList", "@id": url + "#list", "numberOfItems": len(items), "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": i["title"], "description": i["benefit"],
             "url": i["href"] if i["href"].startswith("http") else "https://kunalai.in" + i["href"]} for n, i in enumerate(items)]},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://kunalai.in/"},
            {"@type": "ListItem", "position": 2, "name": "Things I've built", "item": url}]},
    ]}
    ld_json = json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/")
    head = (
        '<!doctype html>\n<html lang="en-IN" data-kr="built">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'
        '<meta name="theme-color" content="#F8F6F0">\n<meta name="author" content="Kunal Mukherjee">\n'
        '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n'
        '<meta property="og:type" content="website">\n<meta property="og:site_name" content="kunalai.in">\n<meta property="og:locale" content="en_IN">\n'
        '<meta property="og:url" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
        '<meta property="og:image" content="https://kunalai.in/og-image.png">\n'
        '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:site" content="@mukherjee_kunal">\n<meta name="twitter:creator" content="@mukherjee_kunal">\n'
        '<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="https://kunalai.in/og-image.png">\n'
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
        '<script type="application/ld+json">\n%s\n</script>\n'
    ) % (E(title), E(desc), url, url, E(title), E(desc), E(title), E(desc), ld_json)
    body = (
        kr_shell.HEAD_BLOCK + '</head>\n<body>\n' + kr_shell.header_html("") +
        '\n<main class="kr-built" id="main"><div class="kr-built-w">'
        '<nav class="kr-crumb" aria-label="Breadcrumb"><a href="/">Home</a> / Things I\'ve built</nav>'
        '<header class="kr-built-hero"><p class="kr-eyebrow">By Kunal Mukherjee</p><h1>Things I\'ve built.</h1>'
        '<p class="kr-built-lede">Free tools, prompts, a framework and a weekly newsletter, all made to help you do more with AI and keep thinking for yourself. Tap any block to open it.</p>'
        '<p class="kr-built-note">All free. No sign-up. <a href="/about/">More about me</a></p></header>'
        + "".join(groups) +
        '</div></main>\n' + kr_shell.footer_html('built/index.html') + '\n</body>\n</html>\n'
    )
    return head + body


def update_home(data):
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    tools = strip_html(data)
    news = news_html(data)
    if "<!--KR-TOOLS-->" in s:
        s = re.sub(r"<!--KR-TOOLS-->[\s\S]*?<!--/KR-TOOLS-->", lambda m: tools, s, count=1)
    else:
        m = re.search(r'<div class="wrap kbg-home"[^>]*>[\s\S]*?</a></div>', s)
        if not m:
            raise SystemExit("home Brain Gym band not found")
        s = s.replace(m.group(0), tools, 1)
        s = re.sub(r"<style>\.kbg-feat\{[\s\S]*?</style>", "", s, count=1)
    if "<!--KR-NEWS-->" in s:
        s = re.sub(r"<!--KR-NEWS-->[\s\S]*?<!--/KR-NEWS-->", lambda m: news, s, count=1)
    else:
        if '<section class="closing">' not in s:
            raise SystemExit("closing section not found")
        s = s.replace('<section class="closing">', news + '<section class="closing">', 1)
    p.write_text(kr_shell.refresh_shared(s, "index.html"), encoding="utf-8")
    print("updated index.html")


def main():
    data = json.loads((ROOT / "data" / "built.json").read_text(encoding="utf-8"))
    out = ROOT / "built" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(built_page(data), encoding="utf-8")
    print("wrote built/index.html")
    update_home(data)


if __name__ == "__main__":
    main()
