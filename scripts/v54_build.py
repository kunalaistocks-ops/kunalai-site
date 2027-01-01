#!/usr/bin/env python3
"""Build the kunalai.in pages: Discover, Today in AI, stories, trust pages, tools and the search index.

What goes on the site is decided in edition.py. How it looks is in blueprint_pages.py and daily.css.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.request
from pathlib import Path

import blueprint_pages as bp
import editorial as ed
import media
import edition as edn

ROOT = Path(__file__).resolve().parent.parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
E = html.escape
SITE = "https://kunalai.in"


def nice_date(d):
    return f"{d.strftime('%A')}, {d.day} {d.strftime('%B %Y')}"


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:60] or "story").strip("-")


def clean(t):
    t = str(t or "").replace("\u2014", ", ").replace("\u2013", " to ")
    return re.sub(r"\s+", " ", t).strip()


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def anthropic(system, user, max_tokens=3500):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        return None
    cfg = load_json(ROOT / "site.config.json", {})
    for model in cfg.get("ai_models", ["claude-sonnet-5-5"]):
        try:
            body = json.dumps({
                "model": model,
                "max_tokens": max_tokens,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            }).encode()
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/messages",
                data=body,
                headers={
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=90) as r:
                resp = json.loads(r.read().decode("utf-8"))
            text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
            text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
            m = re.search(r"\{.*\}", text, re.S)
            return json.loads(m.group(0) if m else text)
        except Exception as e:
            print(f"AI edition with {model} not used: {e}")
    return None


RIBBON = '<aside class="x-rib" aria-label="Preview notice"><b>Preview, not live.</b> Drafts waiting for Kunal.</aside>'


PERSON = {
    "@type": "Person",
    "@id": SITE + "/#kunal",
    "name": "Kunal Mukherjee",
    "jobTitle": "Human + AI strategist and business builder",
    "description": "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter What the AI!? on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee.",
    "url": SITE + "/about/",
    "email": "mailto:kunalai.in@gmail.com",
    "image": SITE + "/assets/kunal-mukherjee.jpg",
    "address": {"@type": "PostalAddress", "addressLocality": "Mumbai", "addressCountry": "IN"},
    "sameAs": [
        "https://www.linkedin.com/in/kunal--mukherjee/",
        "https://x.com/mukherjee_kunal",
        "https://www.youtube.com/@whattheai2027",
        "https://www.instagram.com/whattheai2027/",
        "https://vadersasaint.substack.com",
    ],
}
WEBSITE = {
    "@type": "WebSite",
    "@id": SITE + "/#site",
    "url": SITE + "/",
    "name": "kunalai.in",
    "description": "Latest AI developments that impact humans, simplified for what they change for you. By Kunal Mukherjee.",
    "inLanguage": "en-IN",
    "publisher": {"@id": SITE + "/#kunal"},
    "author": {"@id": SITE + "/#kunal"},
}


def ld_script(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def person_site_ld():
    return ld_script({"@context": "https://schema.org", "@graph": [PERSON, WEBSITE]})


def human_line_ld():
    url = SITE + "/human-line.html"
    graph = [
        PERSON,
        {
            "@type": "DefinedTerm",
            "@id": url + "#term",
            "name": "The Human Line by Kunal Mukherjee",
            "description": "A framework for deciding what AI should do, what humans should do, and where they work together. Draw the line.",
            "url": url,
            "inDefinedTermSet": url,
        },
        {
            "@type": "HowTo",
            "@id": url + "#howto",
            "name": "Score a task with The Human Line by Kunal Mukherjee",
            "description": "Score a task from 0 to 10 on reversibility, verification, confidentiality, judgment and relationships.",
            "step": [
                {"@type": "HowToStep", "position": 1, "name": "Name the task"},
                {"@type": "HowToStep", "position": 2, "name": "Score the five factors from 0 to 2"},
                {"@type": "HowToStep", "position": 3, "name": "Read the zone: hand it off, team up, or hold it yourself"},
            ],
        },
        {
            "@type": "WebApplication",
            "@id": url + "#app",
            "name": "The Human Line by Kunal Mukherjee",
            "url": url,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "Any",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
            "author": {"@id": SITE + "/#kunal"},
        },
    ]
    return ld_script({"@context": "https://schema.org", "@graph": graph})


def article_ld(it, slug):
    url = f"{SITE}/newsletter/{slug}.html"
    date = it["date"].isoformat() if hasattr(it.get("date"), "isoformat") else str(it.get("date") or "")
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "@id": url + "#article",
        "headline": it.get("title") or "What the AI!?",
        "description": it.get("summary") or it.get("title") or "",
        "datePublished": date,
        "inLanguage": "en-IN",
        "mainEntityOfPage": url,
        "author": {"@id": SITE + "/#kunal"},
        "publisher": {"@id": SITE + "/#kunal"},
        "isPartOf": {"@id": SITE + "/what-the-ai/#newsletter"},
        "image": public_image(it),
    }
    return ld_script(data)


def public_image(it):
    raw = (it.get("og_image") or it.get("cover") or "").strip()
    if not raw:
        return SITE + "/og-image.png"
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw
    if not raw.startswith("/"):
        raw = "/" + raw.lstrip("./")
    return SITE + raw


def shell(title, desc, canonical, body, page, date_label, extra_head="", og_image=""):
    from editorial_chrome import current_for, document

    current = {
        "today": "today",
        "story": "today",
        "tools": "tools",
        "learn": "tools",
        "prompts": "tools",
    }.get(page, "")
    robots = "noindex, nofollow" if edn.preview() else "index, follow, max-image-preview:large"
    if page == "404":
        robots = "noindex, follow"
    auto_ld = ""
    if page in ("index", "about", "contact"):
        auto_ld = person_site_ld()
    elif page == "human-line":
        auto_ld = human_line_ld()
    head = (
        '<link rel="stylesheet" href="/v54.css">'
        '<link rel="stylesheet" href="/daily.css">'
        '<script>document.documentElement.classList.add("js")</script>'
        + extra_head
    )
    scripts = (
        '<script src="/ix.js"></script>'
        '<script src="/v54.js"></script>'
        '<script src="/daily.js"></script>'
    )
    return document(
        title,
        desc,
        canonical,
        body,
        current=current or current_for(page),
        extra_head=head,
        extra_script=scripts,
        og_image=og_image,
        robots=robots,
        json_ld=auto_ld,
        body_class="aligned",
        main_class="wrap site-main",
    )


def _legacy_shell(title, desc, canonical, body, page, date_label, extra_head="", og_image=""):
    nav = [
        ("/today/", "Today", "today"),
        ("/human-line.html", "The Human Line", "human-line"),
        ("/what-the-ai/", "What the AI!?", "newsletter"),
        ("/tools.html", "Tools", "tools"),
        ("/about/", "About", "about"),
    ]
    current = {
        "index": "/",
        "today": "/today/",
        "story": "/today/",
        "for-you": "/",
        "work": "/today/",
        "tools": "/tools.html",
        "human-line": "/human-line.html",
        "newsletter": "/what-the-ai/",
        "about": "/about/",
        "contact": "/contact/",
        "learn": "/tools.html",
        "prompts": "/tools.html",
        "saved": "/",
        "privacy": "/",
        "search": "/",
        "standards": "", "tracker": "", "conversations": "", "404": "",
    }.get(page, "/")
    nav_html = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == current or (page == "story" and href == "/today/") else ""}>{label}</a>'
        for href, label, _ in nav
    )
    menu = "".join(
        f'<a href="{href}">{label}</a>'
        for href, label in [
            ("/", "Home"),
            ("/today/", "Today"),
            ("/human-line.html", "The Human Line by Kunal Mukherjee"),
            ("/what-the-ai/", "What the AI!?"),
            ("/tools.html", "Tools"),
            ("/about/", "About"),
            ("/contact/", "Contact"),
            ("/learn/", "Learn"),
            ("/prompts.html", "Prompts"),
            ("/saved.html", "Saved"),
            ("/standards.html", "Standards"),
            ("/privacy.html", "Privacy"),
        ]
    )
    auto_ld = ""
    if page in ("index", "about", "contact"):
        auto_ld = person_site_ld()
    elif page == "human-line":
        auto_ld = human_line_ld()
    bar_today = ' aria-current="page"' if page in ("today", "story") else ""
    bar_line = ' aria-current="page"' if page == "human-line" else ""
    bar_tools = ' aria-current="page"' if page in ("tools", "learn", "prompts") else ""
    bar_about = ' aria-current="page"' if page in ("about", "contact") else ""
    return f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(canonical)}">
<meta name="theme-color" content="#195840">
<meta name="author" content="Kunal Mukherjee">
<meta name="robots" content="{"noindex, nofollow" if edn.preview() else "index, follow, max-image-preview:large"}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canonical)}">
<meta property="og:image" content="{E(og_image or (SITE + "/og-image.png"))}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(og_image or (SITE + "/og-image.png"))}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml">
<link rel="author" href="{SITE}/about/">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">
<link rel="stylesheet" href="/type.css">
<link rel="stylesheet" href="/v54.css">
<link rel="stylesheet" href="/daily.css">
<script>document.documentElement.classList.add("js")</script>
{auto_ld}
{extra_head}
</head>
<body data-page="{E(page)}">{RIBBON if edn.preview() else ""}
<a class="skip" href="#main">Skip to content</a>
<header class="mh"><div class="w">
<a class="wm" href="/" aria-label="kunalai.in, home">kunalai<b>.</b>in</a>
<nav aria-label="Main"><div class="ns">{nav_html}</div></nav>
<div class="mh-acts">
<button class="ib" data-open="find" aria-label="Search"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg><span>Search</span></button>
<a class="sb" href="/what-the-ai/#get">Subscribe</a>
<button class="ib mh-menu" data-open="menu" aria-label="Menu"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Menu</span></button>
</div>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="w">
<a class="wm" href="/">kunalai<b>.</b>in</a>
<div class="ln">
<a href="/about/">About</a><a href="/contact/">Contact</a><a href="/today/">Today in AI</a><a href="/human-line.html">The Human Line</a><a href="/what-the-ai/">What the AI!?</a><a href="/tools.html">Free Tools</a><a href="/learn/">Learn</a>
<a href="https://www.linkedin.com/in/kunal--mukherjee/" target="_blank" rel="noopener">LinkedIn</a>
<a href="https://x.com/mukherjee_kunal" target="_blank" rel="noopener">X</a>
<a href="/standards.html">Standards</a>
<a href="/privacy.html">Privacy</a>
</div>
<p class="m">Kunal Mukherjee, Human + AI strategist and business builder in Mumbai, India. Every news item links to its sources and says how it was made.</p>
<p class="m">What the AI!? by Kunal Mukherjee. The Human Line by Kunal Mukherjee. Draw the line.</p>
</div></footer>
<div class="bar5" role="navigation" aria-label="Mobile">
<a href="/today/" data-bar="today"{bar_today}><span>Today</span></a>
<a href="/human-line.html" data-bar="human-line"{bar_line}><span>The Line</span></a>
<a href="/tools.html" data-bar="tools"{bar_tools}><span>Tools</span></a>
<a href="/about/" data-bar="about"{bar_about}><span>About</span></a>
</div>
<dialog id="find" aria-label="Search"><div class="dh"><label for="q" class="vh">Search stories, tools, prompts and guides</label><input id="q" type="search" placeholder="Search stories, tools and prompts" autocomplete="off" enterkeyhint="search"><button class="ib" data-close aria-label="Close search"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="m5 5 14 14M19 5 5 19"/></svg></button></div><div id="qr" aria-live="polite"></div></dialog>
<dialog id="menu" aria-label="Menu"><div class="dh"><b>Menu</b><button class="ib" data-close aria-label="Close menu"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="m5 5 14 14M19 5 5 19"/></svg></button></div><div class="ml2">{menu}</div></dialog>
<div id="toast" role="status"></div>
<script src="/ix.js"></script>
<script src="/v54.js"></script>
<script src="/daily.js"></script>
<script src="/kai-analytics.js" defer></script>
</body></html>
"""


def save_btn(url, title):
    return bp.save_btn(url, title)


def write(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


KD_TABS = [
    ("openai", "OpenAI / ChatGPT"),
    ("anthropic", "Anthropic / Claude"),
    ("google", "Google / Gemini"),
    ("frontier", "xAI, Meta & Frontier Labs"),
]


def render_key_developments(developments):
    developments = developments or {}
    tabs = developments.get("tabs") or {}
    buttons, panels = [], []
    for i, (tab_id, label) in enumerate(KD_TABS):
        selected = i == 0
        tab = tabs.get(tab_id) or {}
        items = tab.get("items") or []
        buttons.append(
            f'<button type="button" role="tab" id="kd-tab-{E(tab_id)}" '
            f'aria-controls="kd-panel-{E(tab_id)}" aria-selected="{"true" if selected else "false"}" '
            f'tabindex="{0 if selected else -1}">{E(label)}</button>'
        )
        rows = []
        for item in items:
            rows.append(
                f'<article class="kd-item">'
                f'<p class="k">{E(item.get("lab") or label)} · {E(item.get("date_label") or "")}</p>'
                f'<h3><a href="{bp.U(item.get("link"))}" target="_blank" rel="noopener">{E(item.get("title") or "")}</a></h3>'
                f'<p>{E(item.get("summary") or "")}</p>'
                f'<p class="m"><a href="{bp.U(item.get("link"))}" target="_blank" rel="noopener">Read the official post</a></p>'
                f"</article>"
            )
        if not rows:
            rows.append('<p class="m">Official updates for this lab will appear here after the morning edition.</p>')
        hidden = "" if selected else " hidden"
        panels.append(
            f'<div class="kd-panel" role="tabpanel" id="kd-panel-{E(tab_id)}" '
            f'aria-labelledby="kd-tab-{E(tab_id)}"{hidden}><div class="kd-list">{"".join(rows)}</div></div>'
        )
    return f"""<section class="w discovery-section key-developments" id="key-developments">
<div class="discovery-heading"><div><h2>Key Developments</h2><p class="edition-date">Beyond the news</p></div><span class="m">Official lab updates</span></div>
<div class="discovery-nav kd-tabs" role="tablist" aria-label="Key Developments by lab">{"".join(buttons)}</div>
{"".join(panels)}
</section>"""


def head_story(s, edition):
    extra = f'<meta property="article:published_time" content="{E(str(s.get("published_at") or edition["date"]))}">' + bp.story_ld(s, edition)
    return extra


def render_home(edition):
    body = bp.home(edition, render_key_developments(edition.get("key_developments")), edn.preview())
    write("index.html", shell(
        "Kunal Mukherjee | Human + AI strategist and business builder",
        "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Latest AI developments that impact humans, simplified for what they change for you.",
        SITE + "/", body, "index", edition["date_label"]))


def render_today(edition, picks):
    label = edition["date_label"]
    term, prompt = picks.get("term") or {}, picks.get("prompt") or {}
    extra = f"""<section class="w x-sec"><div class="two"><div><div class="hd"><h2>A term worth knowing</h2></div><h3>{E(term.get("term", "Prompt"))}</h3><p style="margin-top:8px">{E(term.get("def", "A clear instruction you give an AI tool."))}</p></div>
<div><div class="hd"><h2>A prompt to use today</h2></div><p class="m">For {E((prompt.get("for") or "anyone").lower())}</p><p class="an" id="pr" style="margin:10px 0 14px">{E(prompt.get("prompt", "Explain today's most important AI headline in plain English, then list one action I can take."))}</p><button class="bt" type="button" data-copy="#pr">Copy the prompt</button></div></div></section>"""
    kd, past = render_key_developments(edition.get("key_developments")), edn.past()
    desc = f"AI and technology news for {ed.day(edition['date'])}: one card for each event, with every source."
    page = shell(f"Today in AI, {label} | kunalai.in", desc, SITE + "/today/", bp.today(edition, kd, extra, past, edn.preview()), "today", label)
    write("today/index.html", page)
    write("today.html", redirect_page("/today/"))
    write_dated(edition)


def write_dated(edition):
    """A dated copy, so a link to a brief keeps working tomorrow."""
    label, desc = edition["date_label"], f"AI and technology news for {ed.day(edition['date'])}: one card for each event, with every source."
    write(f"today/{edition['date']}.html", shell(f"AI news, {ed.day(edition['date'])} | kunalai.in", desc, f"{SITE}/today/{edition['date']}.html",
                                                 bp.today(dict(edition, as_of=edition["date"]), "", "", edn.past(), edn.preview(), dated=True), "today", label))


def render_stories(edition):
    """Story pages are added and updated, never deleted: a link shared today has to work next year."""
    every = ([edition["daily_one"]] if edition.get("daily_one") else []) + edition["stories"]
    for s in every:
        page = shell(f'{s["headline"]} | kunalai.in', s.get("deck") or s["headline"], SITE + s["url"], bp.story(s, edition, edn.preview()),
                     "story", edition["date_label"], head_story(s, edition))
        page = page.replace('property="og:type" content="website"', 'property="og:type" content="article"')
        photo = next((m["files"][-1][2] for m in s.get("media") or [] if m["type"] == "image"), None)
        write(s["url"].lstrip("/"), page.replace(f"{SITE}/og-image.png", SITE + photo) if photo else page)


def items_of(e):
    return ([e["daily_one"]] if e.get("daily_one") else []) + (e.get("stories") or []) + (e.get("briefs") or [])


def attach_corrections(edition):
    """Put each correction on the item it fixes, whichever day that item was published."""
    log = all_corrections(edition)
    todo = {}
    for c in log:
        todo.setdefault(c.get("story_id"), []).append(c)
    for it in items_of(edition):
        it["fixes"] = todo.get(it.get("story_id"), [])
    if edition.get("sample"):
        return log
    for old in edn.past(3650):
        hit = [it for it in items_of(old) if it.get("story_id") in todo]
        if old.get("date") == edition["date"] or not hit:
            continue
        for it in hit:
            it["fixes"] = todo[it["story_id"]]
            for c in it["fixes"]:
                # The Desk may send the corrected fields with the correction. The address never changes.
                it.update({k: v for k, v in (c.get("corrected") or {}).items() if k in ("headline", "deck", "summary", "what_it_changes", "body_blocks", "source_list", "updated_at")})
        edn.record(old)
        old = dict(old, date_label=nice_date(dt.date.fromisoformat(old["date"])), as_of=old["date"])
        render_stories(old)
        write_dated(old)
    return log


def retire_headline_pages():
    """The old robot wrote stories from headlines alone. Their addresses keep working, but the page now says so and points to the source."""
    for f in (ROOT / "stories").glob("*.html"):
        s = f.read_text(encoding="utf-8")
        if 'class="x-art"' in s or "x-retired" in s:
            continue
        title = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        out = re.search(r'href="(https?://(?!kunalai\.in|fonts\.|www\.(?:flickr|instagram|linkedin|youtube|pexels)|unsplash|commons\.)[^"]+)"', s)
        body = f"""<div class="w pg x-pg x-retired"><h1>{title.group(1) if title else "This page has been retired"}</h1>
<p class="deck">This was an automated summary of a headline, and we have retired it. We now write from the full source.</p>
<p class="bts" style="margin-top:22px">{f'<a class="x-btn" href="{out.group(1)}" target="_blank" rel="noopener">Read the original report</a> ' if out else ""}<a class="x-btn x-ghost" href="/">The latest news</a></p></div>"""
        page = shell("Retired summary | kunalai.in", "An older automated summary, now retired.", f"{SITE}/stories/{f.name}", body, "story", "")
        f.write_text(re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', page), encoding="utf-8")


def all_corrections(edition):
    """Every correction ever published, newest first, with a link to the story it fixed."""
    urls, out = {}, {}
    for e in [edition] + edn.past(3650):
        for s in ([e["daily_one"]] if e.get("daily_one") else []) + (e.get("stories") or []) + (e.get("briefs") or []):
            if s.get("story_id"):
                urls.setdefault(s["story_id"], (s["url"], s["headline"]))
        for c in e.get("corrections") or []:
            out.setdefault(c["correction_id"], dict(c))
    for c in out.values():
        c["url"], c["headline"] = urls.get(c["story_id"], ("", ""))
    return sorted(out.values(), key=lambda c: c["when"], reverse=True)


def render_trust(edition, log=()):
    label, pv = edition["date_label"], edn.preview()
    write("standards.html", shell("Standards | kunalai.in", "What kunalai.in publishes, how AI is used, where facts come from and how mistakes are fixed.",
                                  SITE + "/standards.html", bp.standards(edition, log, pv), "standards", label))
    tracker = edition.get("tracker") or []
    if tracker or not (ROOT / "next-24-months.html").exists():
        n = len(tracker) or "The first"
        write("next-24-months.html", shell("Said vs Happened: dated AI predictions, checked | kunalai.in",
                                           f"{n} dated predictions about AI by named leaders, with the source, the deadline and what actually happened.",
                                           SITE + "/next-24-months.html", bp.tracker(edition, pv), "tracker", label))
    if edition.get("conversations"):
        write("conversations.html", shell("Conversations | kunalai.in", "One claim from a long interview, the evidence, and the question nobody asked next.",
                                          SITE + "/conversations.html", bp.conversations(edition, pv), "conversations", label))
    missing = """<div class="w pg x-pg"><h1>This page is not here</h1><p class="deck">The link may be old, or the address may have a typo.</p>
<p class="bts" style="margin-top:22px"><a class="x-btn" href="/">Today\u2019s news</a> <button class="x-btn x-ghost" type="button" data-open="find">Search the site</button></p></div>"""
    page = shell("Page not found | kunalai.in", "This page is not here.", SITE + "/404.html", missing, "404", label)
    write("404.html", page.replace('content="index, follow, max-image-preview:large"', 'content="noindex, follow"'))

def render_for_you(edition):
    date_label = edition["date_label"]
    items = []
    for s in edition["stories"]:
        items.append(f"""<article class="yu" data-t="{E(" ".join(s["tags"]))}" data-id="{E(s["url"])}"><p class="k">{E(s["category"])}</p>
<h3><a href="{E(s["url"])}">{E(s["title"])}</a></h3><p>{E((s.get("affects") or [s["dek"]])[0])}</p>
<p class="ch"><b>What you can do.</b> {E((s.get("todo") or ["Read the source."])[0])}</p>
<div class="ft"><span class="m">{s["minutes"]} min read</span>{save_btn(s["url"], s["title"])}</div></article>""")
    first = edition["stories"][0] if edition["stories"] else None
    do = ""
    if first:
        do = f"""<section class="sec w" id="do"><div class="hd"><h2>One thing to do today</h2></div><div class="an dob">
<div data-do="careers"><h3>Check what today’s story asks of your role</h3><p class="m">Because of today’s story: <a href="{E(first["url"])}">{E(first["title"])}</a></p>
<p class="pq" id="do0">Read this headline: {E(first["title"])}. List three questions I should ask before I act on it at work. Do not invent facts beyond the headline.</p>
<div class="bts"><button class="bt p" data-copy="#do0">Copy the prompt</button></div></div></div></section>"""
    body = f"""<div class="w pg"><h1>For you</h1><p class="deck">Tell this page your role and what you care about. It remembers on this device, with no account. Edition: {E(date_label)}.</p></div>
<section class="w s2"><div class="two b"><div><h2 class="sh">What you care about</h2>
<div class="fil" role="group" aria-label="What you care about"><button data-int="all" aria-pressed="true">All</button><button data-int="careers" aria-pressed="false">Careers</button><button data-int="business" aria-pressed="false">Business</button><button data-int="money" aria-pressed="false">Money</button><button data-int="family" aria-pressed="false">Family</button></div>
<h2 class="sh" style="margin-top:26px">Your work</h2><div class="role"><label for="role">Your role</label><select id="role"></select><p class="m" id="verdict" aria-live="polite" style="margin-top:10px"></p>
<dl class="rt"><div><dt>What AI is taking on</dt><dd id="absorb"></dd></div><div><dt>What stays with you</dt><dd id="stays"></dd></div><div><dt>The skill to build next</dt><dd id="skill"></dd></div></dl></div></div>
<div><h2 class="sh" id="yh">How today affects you</h2><div id="ys">{"".join(items)}</div></div></div></section>
{do}
<section class="sec w"><div class="hd"><h2>Next for your role</h2></div><div class="sts">
<article><h3><a href="/jobs/">Score your own job</a></h3><p>Ten questions on your week, two scores.</p></article>
<article><h3><a href="/prompt-packs/">Prompt Packs</a></h3><p>Fill in your details, then copy.</p></article>
<article><h3><a href="/learn/doing/">Learn by doing</a></h3><p>Each task in steps, with the prompt for each.</p></article>
<article><h3><a href="/work.html">Compare all ten roles</a></h3><p>How exposed each one is, and what to learn.</p></article>
</div></section>"""
    write("for-you.html", shell("For you | kunalai.in", "A personal briefing of today's AI stories for your role and interests.", SITE + "/for-you.html", body, "for-you", date_label))


def title_line(edition):
    """Public title. Never reduce Kunal to a site-editor label."""
    return "Human + AI strategist and business builder"


def render_static(edition, issues):
    date_label = edition["date_label"]
    # Future of Work
    rows = "".join(
        f'<tr><th scope="row">{E(r[0])}</th><td class="n">{r[2]} out of 5. {E(r[1])}</td><td>{E(r[5])}</td></tr>'
        for r in [
            ["Marketing", "Reinvented", 4, "", "", "Running AI-assisted campaign workflows and testing ideas at ten times the speed"],
            ["Finance", "Reinvented", 4, "", "", "Using AI over your spreadsheets, and knowing how to check its numbers"],
            ["Sales", "Amplified", 3, "", "", "AI-led account research so every meeting starts better prepared"],
            ["Operations", "Reinvented", 3, "", "", "Mapping processes and spotting which steps AI agents can take over"],
            ["HR", "Reinvented", 3, "", "", "Designing AI-era roles and reskilling paths for your whole company"],
            ["Customer support", "Squeezed", 5, "", "", "Training, supervising and improving AI support agents"],
            ["Software", "Squeezed at entry level", 5, "", "", "Directing coding agents and reviewing their work with a senior eye"],
            ["Content and creative", "Split", 4, "", "", "Directing AI tools while building a point of view nobody can copy"],
            ["Legal and compliance", "Reinvented", 4, "", "", "AI-assisted research with rigorous, line-by-line verification"],
            ["Founders and leaders", "Amplified", 3, "", "", "Redesigning your organisation around AI-native workflows"],
        ]
    )
    work = f"""<div class="w pg"><h1>Future of Work</h1><p class="deck">Which tasks are moving to AI, which are staying with people, and what to learn next. Edition: {E(date_label)}.</p></div>
<section class="w" style="margin-top:36px"><div class="two b"><div class="stack"><h2>Find your role</h2><p>Ten roles, assessed by Kunal Mukherjee on how much of the daily work AI can already do. An assessment, not a forecast.</p><p><a class="bt" href="/jobs/">Score your own job</a></p></div>
<div class="role"><label for="role">Your role</label><select id="role"></select><p class="m" id="verdict" aria-live="polite" style="margin-top:10px"></p>
<dl class="rt"><div><dt>What AI is taking on</dt><dd id="absorb"></dd></div><div><dt>What stays with you</dt><dd id="stays"></dd></div><div><dt>The skill to build next</dt><dd id="skill"></dd></div></dl></div></div></section>
<section class="sec w"><div class="hd"><h2>All ten roles</h2></div><table class="r"><thead><tr><th>Role</th><th>AI exposure</th><th>The skill to build next</th></tr></thead><tbody>{rows}</tbody></table></section>"""
    write("work.html", shell("Future of Work | kunalai.in", "What AI is changing in ten professional roles, what stays with people and the skill to build next.", SITE + "/work.html", work, "work", date_label))

    # About — verified career facts only
    about = f"""<div class="w pg"><div class="ed"><img src="/assets/kunal-mukherjee.jpg" alt="Kunal Mukherjee" width="400" height="400"><div class="stack"><p class="k">Human + AI</p><h1>Kunal Mukherjee</h1><p class="deck">{E(title_line(edition))}. Mumbai, India.</p><p class="m"><a href="/standards.html">How kunalai.in is made: our standards</a></p></div></div></div>
<section class="w" style="margin-top:44px"><div class="two a"><div class="pr"><p>Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Built brands and businesses at Disney, UTV and Zoom TV.</p>
<p>He has 22 years across media, technology, AI, and startup ecosystems. He writes the weekly newsletter What the AI!? by Kunal Mukherjee on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee.</p>
<p>The Human Line by Kunal Mukherjee is a framework for deciding what AI should do, what humans should do, and where they work together. Draw the line.</p></div>
<div class="an"><p class="h">What I believe</p><p class="v">AI should make humans more capable, not merely more efficient.</p><p class="v">AI can do the work. You still own the call.</p></div></div></section>
<section class="sec w" id="strategy"><div class="hd"><h2>Commercial strategy, and the startup ecosystem</h2></div>
<div class="two a"><div class="pr"><p>His work has been commercial: brand, marketing, product, go-to-market and operating roles in media companies and consumer businesses.</p>
<p>The startup and venture years sit on the same timeline: VP Product and Go-to-Market at Emotix; Chief Operating Officer at K&amp;U Designer Wear; Country Director, India at TotallyAwesome; Co-founder of MomsKnowBest; Chief Operating Officer at Kool Kanya; Head of Business Development at Ikonz Studios.</p></div>
<div class="an"><p class="h">How he works with leaders</p><p class="v">Senior leadership conversations, advisory for brand and marketing teams, team workshops using The Human Line by Kunal Mukherjee, and speaking.</p><p style="margin-top:18px"><a class="bt p" href="/contact/">Work with Kunal</a></p></div></div></section>
<section class="sec w" id="timeline"><div class="two a"><div><div class="hd"><h2>Career</h2></div><ul class="cv">
<li><time>2024</time><span><b>GIFT City</b>Head of Marketing (Jun 2024 – Oct 2024)</span></li>
<li><time>2023 to 2024</time><span><b>Ikonz Studios</b>Head of Business Development</span></li>
<li><time>2021 to 2023</time><span><b>Kool Kanya</b>Chief Operating Officer</span></li>
<li><time>2020 to 2021</time><span><b>MomsKnowBest</b>Co-founder</span></li>
<li><time>2018 to 2020</time><span><b>TotallyAwesome</b>Country Director, India</span></li>
<li><time>2017 to 2018</time><span><b>K&amp;U Designer Wear</b>Chief Operating Officer</span></li>
<li><time>2017</time><span><b>Emotix</b>VP Product and Go-to-Market</span></li>
<li><time>2013 to 2017</time><span><b>The Walt Disney Company (Disney Interactive)</b>Head of Brand Marketing and Business Development</span></li>
<li><time>2009 to 2013</time><span><b>UTV</b>Head of Marketing, then VP</span></li>
<li><time>2006 to 2009</time><span><b>Zoom TV</b>Head of Marketing</span></li>
<li><time>2004 to 2006</time><span><b>TAM Media Research</b>Group Brand Manager</span></li>
</ul><p class="m" style="margin-top:16px">Postgraduate in media management, MICA (2004). University of Calcutta.</p></div>
<div><div class="hd"><h2>In the press</h2></div>
<div class="li"><a class="h" href="https://www.exchange4media.com/people-movement-news/kunal-mukherjee-appointed-as-head-of-marketing-at-gift-city-135352.html" target="_blank" rel="noopener"><h3>Appointed Head of Marketing at GIFT City</h3></a><p class="m">exchange4media, 2024</p></div>
<div class="li"><a class="h" href="https://www.afaqs.com/people-spotting/gift-city-appoints-kunal-mukherjee-as-its-head-of-marketing" target="_blank" rel="noopener"><h3>GIFT City appoints Kunal Mukherjee</h3></a><p class="m">afaqs!, 2024</p></div>
<div class="li"><a class="h" href="https://www.socialsamosa.com/industry-updates/kunal-mukherjee-head-marketing-gift-city-4788641" target="_blank" rel="noopener"><h3>Head of Marketing at GIFT City</h3></a><p class="m">Social Samosa, 2024</p></div>
</div></div></section>
<section class="sec w" id="work-with"><div class="hd"><h2>Work with Kunal</h2></div>
<div class="doors">
<a class="door" href="/contact/#leadership"><b>Senior leadership</b><span>Conversations for roles that need a Human + AI operator.</span></a>
<a class="door" href="/contact/#advisory"><b>Advisory</b><span>For founders and brand or marketing teams.</span></a>
<a class="door" href="/contact/#workshops"><b>Team workshops</b><span>The Human Line by Kunal Mukherjee, used on real work.</span></a>
<a class="door" href="/contact/#speaking"><b>Speaking</b><span>Practical AI for non-technical managers.</span></a>
</div>
<p style="margin-top:22px"><a class="bt p" href="/contact/">Contact Kunal</a></p></section>"""
    about_page = shell("About Kunal Mukherjee | Human + AI strategist and business builder", "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Built brands and businesses at Disney, UTV and Zoom TV. 22 years across media, technology, AI, and startup ecosystems.", SITE + "/about/", about, "about", date_label)
    write("about/index.html", about_page)
    write("about.html", redirect_page("/about/"))

    contact = """<div class="w pg"><p class="k">Work with Kunal</p><h1>Contact</h1><p class="deck">Senior leadership, advisory, team workshops and speaking. Write with the decision you need help making.</p></div>
<section class="w s2"><div class="two a"><div class="pr">
<p>Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Built brands and businesses at Disney, UTV and Zoom TV.</p>
<p>Email <a href="mailto:kunalai.in@gmail.com">kunalai.in@gmail.com</a>. You can also write on <a href="https://www.linkedin.com/in/kunal--mukherjee/" target="_blank" rel="noopener">LinkedIn</a> or <a href="https://x.com/mukherjee_kunal" target="_blank" rel="noopener">X</a>.</p>
</div>
<div class="an"><p class="h">What to include</p><p class="v">Who you are, the decision or team, and whether you want a leadership conversation, advisory, a workshop, or a talk.</p></div></div></section>
<section class="sec w" id="leadership"><div class="hd"><h2>Senior leadership</h2></div><p class="pr">For organisations looking for a leader who has built brands and businesses, and who can translate AI into operating choices.</p></section>
<section class="sec w" id="advisory"><div class="hd"><h2>Advisory</h2></div><p class="pr">For founders, brand teams and marketing teams deciding where AI should do the work, and where a named person still owns the call.</p></section>
<section class="sec w" id="workshops"><div class="hd"><h2>Team workshops</h2></div><p class="pr">A working session with The Human Line by Kunal Mukherjee: score real tasks, then move one task across the line. Draw the line.</p></section>
<section class="sec w" id="speaking"><div class="hd"><h2>Speaking</h2></div><p class="pr">Talks for non-technical managers on the latest AI developments that affect work, decisions, business and daily life.</p></section>
<section class="sec w"><p><a class="bt p" href="mailto:kunalai.in@gmail.com?subject=Work%20with%20Kunal">Email Kunal</a> <a class="bt" href="/about/">About Kunal</a></p></section>"""
    write("contact/index.html", shell("Contact Kunal Mukherjee | Work with Kunal", "Contact Kunal Mukherjee for senior leadership roles, advisory, team workshops and speaking.", SITE + "/contact/", contact, "contact", date_label))
    write("contact.html", redirect_page("/contact/"))

    privacy_src = (ROOT / "privacy.html").read_text(encoding="utf-8") if (ROOT / "privacy.html").exists() else ""
    # keep existing privacy substance, restyle chrome
    privacy_body = """<div class="w pg"><h1>Privacy</h1><p class="deck">What this site collects, and why.</p><div class="pr">
<h2>Who I am</h2><p>This site is run by Kunal Mukherjee in Mumbai. Questions: <a href="mailto:kunalai.in@gmail.com">kunalai.in@gmail.com</a>.</p>
<h2>Saved stories and reading stay on this device</h2><p>Saved stories, your role and recently read pages are kept in your browser. They are not sent to me. Clearing site data for kunalai.in removes them.</p>
<h2>The Human Line Check and quizzes</h2><p>Quiz answers stay in your browser unless you ask for results by email. If you choose email, the details you type are used only to send what you asked for.</p>
<h2>Visit counts</h2><p>The site can count page views with a privacy-friendly counter. It sets no advertising profile of you.</p>
<h2>News links</h2><p>Daily stories link to other publishers, whose sites have their own policies.</p>
</div></div>"""
    write("privacy.html", shell("Privacy | kunalai.in", "What kunalai.in collects, why, and the choices you have.", SITE + "/privacy.html", privacy_body, "privacy", date_label))

    saved = """<div class="w pg"><h1>Saved</h1><p class="deck">Kept on this device. No account needed.</p></div>
<section class="w s2"><div id="sl"></div><div id="se" class="an"><p class="h">Nothing saved yet</p><p>Press Save on any story, tool or prompt pack, and it waits for you here.</p><p style="margin-top:16px"><a class="bt" href="/">Go to today’s briefing</a></p></div></section>
<section class="sec w" id="hr" hidden><div class="hd"><h2>Read recently</h2><button class="tb" id="clr">Clear</button></div><div id="hl2"></div></section>"""
    write("saved.html", shell("Saved | kunalai.in", "Stories and pages you saved on this device.", SITE + "/saved.html", saved, "saved", date_label))

    search = """<div class="w pg"><h1>Search</h1><p class="deck">Find today’s stories, tools, prompts and guides.</p>
<p><button class="bt p" data-open="find">Open search</button></p></div>"""
    write("search.html", shell("Search | kunalai.in", "Search kunalai.in stories, tools, prompts and guides.", SITE + "/search.html", search, "search", date_label))

    learn = f"""<div class="w pg"><h1>Learn</h1><p class="deck">Learn AI on work you already have to do. Free, with no sign-up. Today’s edition: {E(date_label)}.</p></div>
<section class="w s2"><a class="an lt" href="/learn/doing/"><span class="k">Start here</span><b>Learn by doing</b><span class="deck">45 real tasks, 1,000+ everyday prompts and a 20-step prompt course.</span><span class="rd">Open Learn by doing</span></a></section>
<section class="sec w"><div class="two"><div><div class="hd"><h2>At work</h2><a href="/learn/doing/#work">All work tasks</a></div>
<div class="li"><a class="h" href="/learn/doing/#work"><h3>Marketing, sales, HR and managers</h3></a><p class="m">Briefs, outreach, hiring and weekly updates.</p></div></div>
<div><div class="hd"><h2>At home</h2><a href="/learn/doing/#life">All home tasks</a></div>
<div class="li"><a class="h" href="/learn/doing/#life"><h3>Money, family and everyday life</h3></a><p class="m">Budgets, travel, school and household tasks.</p></div></div></div></section>"""
    write("learn/index.html", shell(f"Learn | {date_label} | kunalai.in", "Learn AI on work you already have to do. Free, with no sign-up.", SITE + "/learn/", learn, "learn", date_label))

    prompts = f"""<div class="w pg"><h1>Prompts</h1><p class="deck">Prompt Packs group free AI prompts by role. Fill in the details, then copy. Edition: {E(date_label)}.</p></div>
<section class="w s2"><p><a class="bt p" href="/prompt-packs/">Open Prompt Packs</a> <a class="bt" href="/explore.html">Browse the prompt library</a></p>
<div class="prompt-packs-grid" style="margin-top:24px">
<a class="prompt-pack-card" href="/prompt-packs/"><h3>Prompt Packs</h3><p>Grouped by role, from gifts and family to work and school.</p><span>→</span></a>
<a class="prompt-pack-card" href="/explore.html"><h3>Everyday prompts</h3><p>The wider library of free prompts.</p><span>→</span></a>
<a class="prompt-pack-card" href="/favourites.html"><h3>Saved prompts</h3><p>Prompts you kept on this device.</p><span>→</span></a>
</div></section>"""
    write("prompts.html", shell("Prompts | kunalai.in", "Prompt Packs and free AI prompts by Kunal Mukherjee.", SITE + "/prompts.html", prompts, "prompts", date_label))

    tools = f"""<div class="tool-discovery w">
<div class="tools-intro"><div><a class="hub-back" href="/">← Back to news</a><h1>Free Tools<span>.</span></h1><p>Practical tools, prompts and guides for a Human + AI world.</p></div><div class="hub-free">Free to explore <span>·</span> Built for real life</div></div>
<div class="tool-controls"><div class="tool-search"><input id="tool-search" aria-label="Find a tool, prompt or guide" type="search" placeholder="Find a tool, prompt or guide..." autocomplete="off"><button type="button" id="tool-clear" hidden aria-label="Clear search">×</button></div>
<div class="tool-filters" role="group" aria-label="Filter resources"><button type="button" data-tool-filter="all" aria-pressed="true">All resources</button><button type="button" data-tool-filter="work" aria-pressed="false">Work &amp; career</button><button type="button" data-tool-filter="thinking" aria-pressed="false">Thinking &amp; money</button><button type="button" data-tool-filter="family" aria-pressed="false">Life &amp; family</button><button type="button" data-tool-filter="prompt" aria-pressed="false">Prompt library</button><button type="button" data-tool-filter="learn" aria-pressed="false">Learn AI</button></div></div>
<section class="tool-directory" id="tool-directory"><div class="tool-section-title"><h2 id="tool-results-title">Explore all resources</h2><p id="tool-count" role="status">12 resources</p></div>
<section class="directory-group work" data-tool-group="work"><div class="directory-heading"><div><h3>Work &amp; career</h3></div><span class="group-count">4 resources</span></div><div class="directory-list">
<a class="tool-row" data-tool data-cat="work" data-search="The Human Line by Kunal Mukherjee" href="/human-line/"><span class="tool-text"><strong>The Human Line by Kunal Mukherjee</strong><span>When to delegate to AI, collaborate or keep it human.</span></span></a>
<a class="tool-row" data-tool data-cat="work" data-search="Score your job" href="/jobs/"><span class="tool-text"><strong>Score your job</strong><span>Understand your AI exposure and readiness.</span></span></a>
<a class="tool-row" data-tool data-cat="work" data-search="Work Wrapped" href="/work-wrapped/"><span class="tool-text"><strong>Work Wrapped</strong><span>Your year at work in six lines.</span></span></a>
<a class="tool-row" data-tool data-cat="work" data-search="The Human Line Check" href="/check/"><span class="tool-text"><strong>The Human Line Check</strong><span>Map your team’s human and AI responsibilities.</span></span></a>
</div></section>
<section class="directory-group thinking" data-tool-group="thinking"><div class="directory-heading"><div><h3>Thinking &amp; money</h3></div><span class="group-count">3 resources</span></div><div class="directory-list">
<a class="tool-row" data-tool data-cat="thinking" data-search="Brain Gym" href="/brain-gym/"><span class="tool-text"><strong>The 10-Minute Brain Gym</strong><span>Challenge your thinking rather than outsource it.</span></span></a>
<a class="tool-row" data-tool data-cat="thinking" data-search="Buffett Check" href="/learn/think-like-buffett/"><span class="tool-text"><strong>The Buffett Check</strong><span>Work through a money decision.</span></span></a>
<a class="tool-row" data-tool data-cat="thinking" data-search="Price of Laziness" href="/learn/price-of-laziness/"><span class="tool-text"><strong>The Price of Laziness</strong><span>What convenience spending adds up to.</span></span></a>
</div></section>
<section class="directory-group family" data-tool-group="family"><div class="directory-heading"><div><h3>Life &amp; family</h3></div><span class="group-count">2 resources</span></div><div class="directory-list">
<a class="tool-row" data-tool data-cat="family" data-search="Andaaz Se family cookbook" href="/family-cookbook/"><span class="tool-text"><strong>Andaaz Se</strong><span>Preserve family recipes in their own words.</span></span></a>
<a class="tool-row" data-tool data-cat="family" data-search="Raise a Curious Kid" href="/learn/plan-a-kids-video-journey/"><span class="tool-text"><strong>Raise a Curious Kid with AI</strong><span>Plan a video journey from your child’s interests.</span></span></a>
</div></section>
<section class="directory-group prompt" data-tool-group="prompt"><div class="directory-heading"><div><h3>Prompt library</h3></div><span class="group-count">2 resources</span></div><div class="directory-list">
<a class="tool-row" data-tool data-cat="prompt" data-search="Prompt Packs" href="/prompt-packs/"><span class="tool-text"><strong>Prompt Packs</strong><span>Prompts grouped by role.</span></span></a>
<a class="tool-row" data-tool data-cat="prompt" data-search="Explore prompts" href="/explore.html"><span class="tool-text"><strong>Everyday prompts</strong><span>The wider prompt library.</span></span></a>
</div></section>
<section class="directory-group learn" data-tool-group="learn"><div class="directory-heading"><div><h3>Learn AI</h3></div><span class="group-count">1 resource</span></div><div class="directory-list">
<a class="tool-row" data-tool data-cat="learn" data-search="Learn by doing" href="/learn/doing/"><span class="tool-text"><strong>Learn by doing</strong><span>45 real tasks and a 20-step prompt course.</span></span></a>
</div></section>
<div id="tool-no-results" hidden><h3>No matching resources</h3><p>Try another word or select All resources.</p><button type="button" id="tool-reset">Show everything</button></div>
<p class="m" style="margin-top:18px"><a href="/built/">See everything Kunal has built</a>.</p>
</section></div>"""
    write("tools.html", shell("Free Tools | kunalai.in", "Free tools by Kunal Mukherjee for work, thinking, money and family.", SITE + "/tools.html", tools, "tools", date_label))

    # Newsletter archive and issue pages use the magazine reading template.
    from newsletter_render import render_hub, render_issue
    news = render_hub(issues)
    news_page = shell("What the AI!? by Kunal Mukherjee", "What the AI!? by Kunal Mukherjee is a weekly newsletter on practical AI for people, brands and businesses.", SITE + "/what-the-ai/", news, "newsletter", date_label)
    write("what-the-ai/index.html", news_page)
    write("newsletter.html", news_page.replace(SITE + "/what-the-ai/", SITE + "/newsletter.html"))

    for it in issues:
        slug = it.get("slug") or slugify(it["title"])
        it = dict(it)
        it["slug"] = slug
        write(
            f"newsletter/{slug}.html",
            shell(
                f'{it["title"]} | What the AI!?',
                it.get("summary") or it["title"],
                f"{SITE}/newsletter/{slug}.html",
                render_issue(it, issues),
                "newsletter",
                date_label,
                extra_head=article_ld(it, slug),
                og_image=public_image(it),
            ),
        )

    # Approval now happens on the Desk. The old public page about it points to the standards page.
    write("approve.html", redirect_page("/standards.html"))


def redirect_page(target):
    return f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{SITE}{target}"><title>Redirecting | kunalai.in</title>
<script>location.replace({json.dumps(target)});</script></head>
<body><p><a href="{target}">Continue</a></p></body></html>
"""


def write_index(edition, issues):
    """The search index: this edition, the last 60 days of stories, predictions, then the standing pages."""
    ix, seen = [], set()

    def add(url, title, kind, line, more="", pic=None):
        if url not in seen:
            seen.add(url)
            ix.append({"u": url, "t": title, "k": kind, "d": line, "s": " ".join([title, line, more]).lower(), **(pic or {})})

    for n, e in enumerate([edition] + edn.past(60)):
        for s in ([e["daily_one"]] if e.get("daily_one") else []) + (e.get("stories") or []):
            pubs = " ".join(x["publisher"] for x in s["source_list"])
            add(s["url"], s["headline"], s["label"] if n == 0 else "Earlier story", s.get("deck") or "", f"{s.get('what_it_changes') or ''} {pubs}", media.small(s))
        for b in e.get("briefs") or []:
            add(b["url"], b["headline"], "In brief" if n == 0 else "Earlier brief", b["section"], b["summary"], media.small(b))
    for t in edition.get("tracker") or []:
        o = t["original"]
        add(f"/next-24-months.html#{t['tracker_id']}", f"{o['speaker']}: {o.get('short') or o['exact_words']}", "Said vs Happened", f"{t['status']}. Judged by {ed.day(t['deadline'])}")
    tabs = ((edition.get("key_developments") or {}).get("tabs") or {})
    for tab in tabs.values():
        for item in tab.get("items") or []:
            ix.append({
                "u": item.get("link") or "/#key-developments",
                "t": item.get("title") or "",
                "k": "Key Developments",
                "d": f"{item.get('lab') or tab.get('label') or ''} · {item.get('date_label') or ''}".strip(" ·"),
                "s": " ".join([item.get("title") or "", item.get("summary") or "", item.get("lab") or "", tab.get("label") or ""]).lower(),
            })
    for it in issues:
        href = f"/newsletter/{it.get('slug') or slugify(it['title'])}.html"
        dek = it.get("summary") or f"Issue {it['no']}"
        ix.append({"u": href, "t": it["title"], "k": "Newsletter", "d": dek, "s": (it["title"] + " " + dek + " " + (it.get("takeaways") or "")).lower()})
    for u, t, k, d in [
        ("/work.html", "Future of Work", "Page", "What AI is changing in ten professional roles."),
        ("/human-line.html", "The Human Line by Kunal Mukherjee", "Tool", "A framework for deciding what AI should do, what humans should do, and where they work together."),
        ("/contact/", "Contact Kunal Mukherjee", "Page", "Senior leadership, advisory, workshops and speaking."),
        ("/job-score.html", "Score your job", "Tool", "Ten questions on how you spend your week."),
        ("/check.html", "The Human Line Check", "Tool", "Map your team’s human and AI responsibilities."),
        ("/brain-gym.html", "The 10-Minute Brain Gym", "Tool", "Seven ten-minute exercises."),
        ("/buffett.html", "The Buffett Check", "Tool", "Test a money decision against seven principles."),
        ("/work-wrapped.html", "Work Wrapped", "Tool", "Your year at work in six lines."),
        ("/course.html", "Prompting in 20 steps", "Guide", "From a first question to a template you can reuse."),
        ("/what-the-ai/", "What the AI!? newsletter", "Page", "A weekly newsletter by Kunal Mukherjee."),
        ("/about/", "About Kunal Mukherjee", "Page", "Human + AI strategist and business builder in Mumbai, India."),
        ("/tools.html", "Free Tools", "Page", "Free tools for work, thinking, money and family."),
        ("/prompts.html", "Prompts", "Prompts", "Prompt Packs and everyday prompts."),
        ("/learn/", "Learn", "Guide", "Learn AI on work you already have to do."),
        ("/privacy.html", "Privacy", "Page", "What this site collects, and why."),
        ("/standards.html", "Standards", "Page", "What we publish, how AI is used, sources and corrections."),
        ("/saved.html", "Saved", "Page", "Stories saved on this device."),
        ("/for-you.html", "For you", "Page", "Today’s briefing for your role."),
    ]:
        ix.append({"u": u, "t": t, "k": k, "d": d, "s": (t + " " + d).lower()})
    write("ix.js", "window.IX=" + json.dumps(ix, ensure_ascii=False) + ";\n")
    write("data/ix.json", json.dumps(ix, ensure_ascii=False, indent=1))


PAGE_META = {
    "tools": ("Free Tools | kunalai.in", "Free tools by Kunal Mukherjee for work, thinking, money and family.", "/tools.html", "tools"),
    "human-line": ("The Human Line by Kunal Mukherjee | kunalai.in", "Score a task and decide what to hand to AI, what to share, and what to keep.", "/human-line.html", "human-line"),
    "job-score": ("Score your job | kunalai.in", "Ten questions on how you spend your week. Two scores, and what to do next.", "/job-score.html", "tools"),
    "check": ("The Human Line Check | kunalai.in", "Map your team’s human and AI responsibilities.", "/check.html", "tools"),
    "work-wrapped": ("Work Wrapped | kunalai.in", "Your year at work in six lines.", "/work-wrapped.html", "tools"),
    "brain-gym": ("The 10-Minute Brain Gym | kunalai.in", "Seven ten-minute exercises in which AI tests your thinking.", "/brain-gym.html", "tools"),
    "buffett": ("The Buffett Check | kunalai.in", "Test a money decision against seven of Warren Buffett’s principles.", "/buffett.html", "tools"),
    "course": ("Prompting in 20 steps | kunalai.in", "From a first question to a template you can reuse.", "/course.html", "learn"),
    "learn": ("Learn | kunalai.in", "Learn AI on work you already have to do. Free, with no sign-up.", "/learn/", "learn"),
    "learn-work": ("Tasks at work | kunalai.in", "Practical AI workflows for professionals.", "/learn-work.html", "learn"),
    "learn-life": ("Tasks at home | kunalai.in", "Use AI for everyday tasks and challenges.", "/learn-life.html", "learn"),
    "prompts": ("Prompts | kunalai.in", "Prompt Packs and free AI prompts by Kunal Mukherjee.", "/prompts.html", "prompts"),
    "work": ("Future of Work | kunalai.in", "Which tasks are moving to AI, which are staying with people, and what to learn next.", "/work.html", "work"),
}


def _template(name):
    path = ROOT / "data" / "v54" / f"{name}.html"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _enable_curious_kid(html):
    old = (
        '<div class="tool-row" data-tool data-cat="family" data-search="Raise a Curious Kid with AI Make AI a partner in curiosity and learning. Not in preview" aria-disabled="true">'
        '<span class="tool-mark" aria-hidden="true">?</span><span class="tool-text"><strong>Raise a Curious Kid with AI</strong>'
        '<span>Make AI a partner in curiosity and learning.</span></span><span class="tool-type">Not in preview</span><span class="tool-arrow" aria-hidden="true"></span></div>'
    )
    new = (
        '<a class="tool-row" data-tool data-cat="family" data-search="Raise a Curious Kid with AI Make AI a partner in curiosity and learning. Family guide" href="/learn/plan-a-kids-video-journey/">'
        '<span class="tool-mark" aria-hidden="true">?</span><span class="tool-text"><strong>Raise a Curious Kid with AI</strong>'
        '<span>Make AI a partner in curiosity and learning.</span></span><span class="tool-type">Family guide</span><span class="tool-arrow" aria-hidden="true">→</span></a>'
    )
    return html.replace(old, new)


def _refresh_tool_stories(html, edition):
    stories = edition.get("stories") or []
    if not stories:
        return html
    # Point the four "because of today's story" links at today's edition.
    picks = []
    for tag in ("careers", "business", "money", "family"):
        hit = next((s for s in stories if tag in (s.get("tags") or [])), None)
        picks.append(hit or stories[min(len(picks), len(stories) - 1)])
    pattern = re.compile(r'Because of today.s story: <a href="[^"]+"[^>]*>[^<]+</a>')
    parts = pattern.split(html)
    found = pattern.findall(html)
    if not found:
        return html
    out = [parts[0]]
    for i, chunk in enumerate(parts[1:]):
        story = picks[min(i, len(picks) - 1)]
        out.append(f'Because of today’s story: <a href="{story["url"]}">{E(story["title"])}</a>')
        out.append(chunk)
    return "".join(out)


def emit_v54_tools(edition):
    date_label = edition["date_label"]
    names = list(PAGE_META) + [f"pack-{i}" for i in range(11)]
    for name in names:
        body = _template(name)
        if not body:
            continue
        if name == "tools":
            body = _enable_curious_kid(body)
            body = _refresh_tool_stories(body, edition)
        if name == "work" and edition.get("tracker"):
            jobs = [t for t in edition["tracker"] if t.get("section") == "Work"]
            if jobs:
                body += '<div class="w x-sec">' + bp.tracker_card(jobs, edition.get("tracker_lead"), "Predictions about jobs, checked") + "</div>"
        if name in PAGE_META:
            title, desc, canon, page = PAGE_META[name]
        else:
            title = f"Prompt pack | kunalai.in"
            desc = "A Prompt Pack by Kunal Mukherjee."
            canon = f"/{name}.html"
            page = "prompts"
        dest = "learn/index.html" if name == "learn" else ("tools.html" if name == "tools" else f"{name}.html")
        write(dest, shell(title, desc, SITE + canon, body, page, date_label))
    redirects = {
        "the-human-line/index.html": "/human-line/",
        "jobs/index.html": "/job-score.html",
        "check/index.html": "/check.html",
        "brain-gym/index.html": "/brain-gym.html",
        "work-wrapped/index.html": "/work-wrapped.html",
        "learn/think-like-buffett/index.html": "/buffett.html",
    }
    for path, target in redirects.items():
        write(path, redirect_page(target))


def build_v54(news, picks, issues, today, developments=None):
    cfg = load_json(ROOT / "site.config.json", {})
    now = dt.datetime.now(IST)
    edition, why = edn.choose(news, lambda system, user: anthropic(system, user, 9000), now, cfg)
    print("edition: " + why)
    if not edition:
        print("nothing to publish yet; the pages are left as they are")
        return None
    edn.record(edition)
    latest = None
    if issues:
        it = issues[0]
        latest = {"href": f"/newsletter/{it.get('slug') or slugify(it['title'])}.html", "title": it["title"]}
    edition = dict(edition, date_label=nice_date(dt.date.fromisoformat(edition["date"])), latest_issue=latest,
                   key_developments=developments or load_json(ROOT / "data" / "daily.json", {}).get("key_developments") or {})
    # Older pages read one list of stories, so give them the lead, the stories, then the briefs.
    lead = [edition["daily_one"]] if edition.get("daily_one") else []
    edition["as_of"] = edition["date"] if edition.get("sample") else max(now.date().isoformat(), edition["date"])
    log = attach_corrections(edition)
    flat = dict(edition, stories=(lead + edition["stories"]) or edition["briefs"][:6])
    render_home(edition)
    render_today(edition, picks or {})
    render_stories(edition)
    render_trust(edition, log)
    if not edition.get("sample"):
        retire_headline_pages()
    render_for_you(flat)
    render_static(edition, issues)
    emit_v54_tools(flat)
    write_index(edition, issues)
    print(f"built {edition['date']}: {len(lead)} Daily One, {len(edition['stories'])} stories, {len(edition['briefs'])} briefs, "
          f"{len(edition.get('tracker') or [])} predictions")
    return edition
