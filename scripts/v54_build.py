#!/usr/bin/env python3
"""Generate the Discovery v5.4 pages and today's news edition for kunalai.in."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
E = html.escape
SITE = "https://kunalai.in"
SAVE_SVG = (
    '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">'
    '<path d="M6 3.5h12v17l-6-4.6-6 4.6z"/></svg>'
)
CAT_IMG = {
    "careers": "/assets/discovery/img-01.jpg",
    "business": "/assets/discovery/img-03.jpg",
    "money": "/assets/discovery/img-02.jpg",
    "family": "/assets/discovery/img-05.jpg",
}
STORY_IMGS = [
    "/assets/discovery/img-01.jpg",
    "/assets/discovery/img-02.jpg",
    "/assets/discovery/img-03.jpg",
    "/assets/discovery/img-04.jpg",
    "/assets/discovery/img-05.jpg",
    "/assets/discovery/img-06.jpg",
]
INTEREST_WORDS = {
    "careers": ("job", "jobs", "hiring", "career", "work", "worker", "employee", "layoff", "skill", "office", "manager"),
    "business": ("business", "company", "startup", "market", "brand", "retail", "enterprise", "ceo", "firm", "industry"),
    "money": ("price", "bank", "money", "cost", "pay", "fraud", "invest", "rupee", "phone", "subscription", "finance"),
    "family": ("child", "children", "school", "family", "parent", "home", "privacy", "student", "teen", "health"),
}


def nice_date(d):
    return f"{d.strftime('%A')}, {d.day} {d.strftime('%B %Y')}"


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:60] or "story").strip("-")


def clean(t):
    t = str(t or "").replace("\u2014", ", ").replace("\u2013", " to ")
    return re.sub(r"\s+", " ", t).strip()


def interests_for(title, region=""):
    blob = (title or "").lower()
    tags = [k for k, words in INTEREST_WORDS.items() if any(w in blob for w in words)]
    if region == "India" and "business" not in tags:
        tags.append("business")
    return tags or ["business"]


def category_label(tags):
    return {
        "careers": "Work & careers",
        "business": "Business",
        "money": "Money & technology",
        "family": "Life & family",
    }.get(tags[0], "AI & technology")


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def approved_map(today):
    data = load_json(ROOT / "data" / "approved_analysis.json", {})
    if not data:
        return {}
    if data.get("date") and data.get("date") != today.isoformat():
        return {}
    out = {}
    stories = data.get("stories") or data.get("items") or data
    if isinstance(stories, dict) and "stories" not in data and "items" not in data:
        # allow {slug: {...}}
        if all(isinstance(v, (dict, list, str)) for v in stories.values()):
            stories = [{"id": k, **(v if isinstance(v, dict) else {"analysis": v})} for k, v in stories.items()]
    if isinstance(stories, list):
        for item in stories:
            if not isinstance(item, dict):
                continue
            key = item.get("slug") or item.get("id") or item.get("title") or ""
            if key:
                out[key] = item
                out[slugify(key)] = item
    return out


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


def fallback_story(item, n, today):
    title = clean(item["title"])
    tags = interests_for(title, item.get("region", ""))
    slug = slugify(title)
    dek = f"{item.get('source', 'News')} · {item.get('region', 'World')}"
    happened = (
        f"{item.get('source', 'The publisher')} published this report: {title}. "
        "This page restates the headline only. Open the original story for the full account."
    )
    return {
        "slug": slug,
        "url": f"/stories/{slug}.html",
        "title": title,
        "short_title": title,
        "dek": dek,
        "category": category_label(tags),
        "tags": tags,
        "minutes": 2,
        "source": item.get("source", "News"),
        "link": item["link"],
        "region": item.get("region", "World"),
        "when": item["when"].isoformat() if hasattr(item.get("when"), "isoformat") else str(item.get("when", "")),
        "image": STORY_IMGS[n % len(STORY_IMGS)],
        "image_alt": title,
        "image_credit": "",
        "image_license": "",
        "image_source": "",
        "happened": [happened],
        "matters": ["The original report is the source of record. This briefing points you to it and names why a reader in India might care."],
        "affects": ["If this touches your work, money or household, read the source before you act on a forwarded summary."],
        "todo": [
            "Open the original report and note the date, the publisher and the claim.",
            "Write one sentence on what would change for you if the report is right.",
            "Share the source link, not a screenshot without context.",
        ],
        "give_ai": "Summarise only what this source page says, and list any claim you cannot verify from the page.",
        "keep": "Decide whether the claim is solid enough to act on.",
        "why": dek,
        "order": n,
    }


def fallback_brief(item, n):
    title = clean(item["title"])
    tags = interests_for(title, item.get("region", ""))
    bid = slugify(title)[:40]
    return {
        "id": bid,
        "title": title,
        "kicker": f"{category_label(tags)}, {item.get('region', 'World')}",
        "tags": tags,
        "summary": f"{item.get('source', 'News')} reports: {title}.",
        "changes": "Read the original report before you treat a headline as settled.",
        "source": item.get("source", "News"),
        "link": item["link"],
        "when": item["when"].strftime("%-d %B") if hasattr(item.get("when"), "strftime") else "",
        "order": n,
    }


AI_SYSTEM = """You write the daily AI news edition for kunalai.in, edited in Mumbai by Kunal Mukherjee.
Plain, warm English. Short sentences. No em dashes or en dashes. No politics.
Use ONLY facts present in the headline and source name. Never invent numbers, quotes, dates or names.
If a detail is not in the headline, stay general.

Reply with JSON only:
{"stories":[{"n":1,"title":"...","short_title":"...","dek":"...","category":"...","tags":["careers"],
 "happened":["..."],"matters":["..."],"affects":["..."],"todo":["...","...","..."],
 "give_ai":"...","keep":"...","why":"..."}],
 "briefs":[{"n":1,"title":"...","kicker":"...","tags":["business"],"summary":"...","changes":"..."}]}

Rules:
- stories: one object per featured headline, n matching the number given.
- title is a clear rewrite of the headline, under 90 characters.
- dek is one sentence under 140 characters.
- tags from: careers, business, money, family.
- happened, matters, affects: one or two short paragraphs each, headline facts only.
- todo: three practical steps a reader can take without inventing facts.
- briefs: one object per brief headline.
- Nothing under Kunal's name. Analysis is added later only if he approves it."""


def synthesise(features, briefs, today):
    lines = ["Featured headlines:"]
    for i, it in enumerate(features, 1):
        lines.append(f"{i}. {it['title']} ({it['source']}, {it.get('region', 'World')})")
    lines.append("Brief headlines:")
    for i, it in enumerate(briefs, 1):
        lines.append(f"{i}. {it['title']} ({it['source']}, {it.get('region', 'World')})")
    data = anthropic(AI_SYSTEM, f"Date: {nice_date(today)}\n\n" + "\n".join(lines), max_tokens=9000)
    stories = [fallback_story(it, i, today) for i, it in enumerate(features)]
    brief_out = [fallback_brief(it, i) for i, it in enumerate(briefs)]
    if not data:
        return stories, brief_out
    by_n = {int(s.get("n", 0)): s for s in data.get("stories") or [] if isinstance(s, dict)}
    for i, story in enumerate(stories, 1):
        src = by_n.get(i) or {}
        for key in ("title", "short_title", "dek", "category", "give_ai", "keep", "why"):
            if src.get(key):
                story[key] = clean(src[key])
        if src.get("tags"):
            story["tags"] = [t for t in src["tags"] if t in INTEREST_WORDS] or story["tags"]
        for key in ("happened", "matters", "affects", "todo"):
            vals = src.get(key)
            if isinstance(vals, list) and vals:
                story[key] = [clean(v) for v in vals if clean(v)]
        story["slug"] = slugify(story["title"])
        story["url"] = f"/stories/{story['slug']}.html"
        story.setdefault("image", STORY_IMGS[(i - 1) % len(STORY_IMGS)])
    b_n = {int(s.get("n", 0)): s for s in data.get("briefs") or [] if isinstance(s, dict)}
    for i, brief in enumerate(brief_out, 1):
        src = b_n.get(i) or {}
        for key in ("title", "kicker", "summary", "changes"):
            if src.get(key):
                brief[key] = clean(src[key])
        if src.get("tags"):
            brief["tags"] = [t for t in src["tags"] if t in INTEREST_WORDS] or brief["tags"]
        brief["id"] = slugify(brief["title"])[:40]
    return stories, brief_out


def attach_analysis(stories, today):
    approved = approved_map(today)
    if not approved:
        return stories
    for story in stories:
        hit = approved.get(story["slug"]) or approved.get(story["title"]) or approved.get(story.get("short_title", ""))
        if not hit:
            continue
        analysis = hit.get("analysis") or hit.get("text") or hit.get("paragraphs")
        if isinstance(analysis, str):
            analysis = [p.strip() for p in re.split(r"\n\s*\n", analysis) if p.strip()]
        if analysis:
            story["analysis"] = [clean(p) for p in analysis]
            story["take"] = clean(hit.get("take") or analysis[0])
    return stories


def pick_edition(news):
    cfg = load_json(ROOT / "site.config.json", {})
    feat_max = int(cfg.get("story_count_max", 15))
    brief_max = int(cfg.get("brief_count_max", 20))
    features, briefs, used = [], [], set()
    india = [n for n in news if n.get("region") == "India"]
    rest = [n for n in news if n.get("region") != "India"]
    ordered = india[:6] + rest + india[6:]
    for it in ordered:
        key = it["title"].lower()
        if key in used:
            continue
        used.add(key)
        if len(features) < feat_max:
            features.append(it)
        elif len(briefs) < brief_max:
            briefs.append(it)
        if len(features) >= feat_max and len(briefs) >= brief_max:
            break
    return features, briefs


def shell(title, desc, canonical, body, page, date_label, extra_head=""):
    nav = [
        ("/", "Discover", "index"),
        ("/today.html", "Today in AI", "today"),
        ("/for-you.html", "For you", "for-you"),
        ("/work.html", "Future of Work", "work"),
        ("/tools.html", "Free Tools", "tools"),
        ("/what-the-ai/", "Newsletter", "newsletter"),
        ("/about/", "About", "about"),
    ]
    current = {
        "index": "/",
        "today": "/today.html",
        "story": "/today.html",
        "for-you": "/for-you.html",
        "work": "/work.html",
        "tools": "/tools.html",
        "newsletter": "/what-the-ai/",
        "about": "/about/",
        "learn": "/learn/",
        "prompts": "/prompts.html",
        "saved": "/saved.html",
        "privacy": "/privacy.html",
        "search": "/",
    }.get(page, "/")
    nav_html = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == current or (page == "story" and href == "/today.html") else ""}>{label}</a>'
        for href, label, _ in nav
    )
    menu = "".join(
        f'<a href="{href}">{label}</a>'
        for href, label in [
            ("/today.html", "Today in AI"),
            ("/work.html", "Future of Work"),
            ("/human-line.html", "The Human Line by Kunal Mukherjee"),
            ("/tools.html", "Free Tools"),
            ("/prompts.html", "Prompts"),
            ("/learn/", "Learn"),
            ("/what-the-ai/", "Newsletter"),
            ("/about/", "About"),
            ("/for-you.html", "For you"),
            ("/saved.html", "Saved"),
            ("/privacy.html", "Privacy"),
        ]
    )
    bar_today = ' aria-current="page"' if page in ("index", "today", "story") else ""
    bar_you = ' aria-current="page"' if page == "for-you" else ""
    bar_tools = ' aria-current="page"' if page == "tools" else ""
    bar_saved = ' aria-current="page"' if page == "saved" else ""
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
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canonical)}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:type" content="website">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;700;800&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap">
<link rel="stylesheet" href="/v54.css">
{extra_head}
</head>
<body data-page="{E(page)}">
<a class="skip" href="#main">Skip to content</a>
<header class="mh"><div class="w">
<a class="wm" href="/" aria-label="kunalai.in, home">kunalai<b>.</b>in</a>
<p class="m dt">{E(date_label)}</p>
<button class="ib" data-open="find" aria-label="Search"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg><span>Search</span></button>
<a class="free-tools-cta" href="/tools.html">Free Tools <span aria-hidden="true">↗</span></a>
<a class="sb" href="/what-the-ai/#get">Subscribe</a>
</div></header>
<nav aria-label="Main"><div class="w ns">{nav_html}</div></nav>
<main id="main">
{body}
</main>
<footer><div class="w">
<a class="wm" href="/">kunalai<b>.</b>in</a>
<div class="ln">
<a href="/about/">About</a><a href="/tools.html">Free Tools</a><a href="/prompts.html">Prompts</a><a href="/learn/">Learn</a>
<a href="https://www.linkedin.com/in/kunal--mukherjee/" target="_blank" rel="noopener">LinkedIn</a>
<a href="https://www.instagram.com/whattheai2027/" target="_blank" rel="noopener">Instagram</a>
<a href="https://www.youtube.com/@whattheai2027" target="_blank" rel="noopener">YouTube</a>
<a href="/privacy.html">Privacy</a>
</div>
<p class="m">Every news story links to its source. Edited in Mumbai by Kunal Mukherjee.</p>
<p class="m">What the AI!? by Kunal Mukherjee. The Human Line by Kunal Mukherjee. Draw the line.</p>
</div></footer>
<div class="bar5">
<a href="/" data-bar="index"{bar_today}><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M3.5 5h17v14.5h-17zM3.5 9.5h17M12 13h5M12 16h5M7 13h2v3H7z"/></svg><span>Today</span></a>
<a href="/for-you.html" data-bar="for-you"{bar_you}><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 20.5c.8-4 4-6 8-6s7.2 2 8 6"/></svg><span>For you</span></a>
<a href="/tools.html" data-bar="tools"{bar_tools}><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.2"/><circle cx="9" cy="17" r="2.2"/></svg><span>Free tools</span></a>
<a href="/saved.html" data-bar="saved"{bar_saved}><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M6 3.5h12v17l-6-4.6-6 4.6z"/></svg><span>Saved</span><em data-n hidden></em></a>
<button data-open="menu"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Menu</span></button>
</div>
<dialog id="find" aria-label="Search"><div class="dh"><label for="q" class="vh">Search stories, tools, prompts and guides</label><input id="q" type="search" placeholder="Search stories, tools and prompts" autocomplete="off" enterkeyhint="search"><button class="ib" data-close aria-label="Close search"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="m5 5 14 14M19 5 5 19"/></svg></button></div><div id="qr" aria-live="polite"></div></dialog>
<dialog id="menu" aria-label="Menu"><div class="dh"><b>Menu</b><button class="ib" data-close aria-label="Close menu"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="m5 5 14 14M19 5 5 19"/></svg></button></div><div class="ml2">{menu}</div></dialog>
<div id="toast" role="status"></div>
<script src="/ix.js"></script>
<script src="/v54.js"></script>
</body></html>
"""


def save_btn(url, title):
    return (
        f'<button class="sv" data-save="{E(url)}" aria-pressed="false" aria-label="Save: {E(title)}">'
        f"{SAVE_SVG}<span>Save</span></button>"
    )


def card(story, lead=False):
    tags = " ".join(story["tags"])
    load = "eager" if lead else "lazy"
    prio = ' fetchpriority="high"' if lead else ""
    alt = E(story.get("image_alt") or story["title"])
    return f"""<article class="nc discovery-card{" ld" if lead else ""}" data-t="{E(tags)}" data-id="{E(story["url"])}" data-o="{story["order"]}">
<div class="image-wrap"><a class="card-photo" href="{E(story["url"])}" tabindex="-1" aria-hidden="true"><img src="{E(story["image"])}" alt="{alt}" width="627" height="418" loading="{load}"{prio}></a>{save_btn(story["url"], story["title"])}</div>
<div class="card-body"><div class="card-meta"><span class="category">{E(story["category"])}</span><span>{story["minutes"]} min</span></div>
<h2><a href="{E(story["url"])}">{E(story.get("short_title") or story["title"])}</a></h2>
<p>{E(story["dek"])}</p></div></article>"""


def brief_html(brief, today_href="/today.html"):
    tags = " ".join(brief["tags"])
    save_id = f"{today_href}#{brief['id']}"
    return f"""<details class="nb" id="{E(brief["id"])}" data-t="{E(tags)}" data-id="{E(save_id)}" data-o="{brief["order"]}">
<summary><span><span class="k">{E(brief["kicker"])}</span><b>{E(brief["title"])}</b></span></summary>
<div class="bb"><p>{E(brief["summary"])}</p><p class="ch"><b>What it changes.</b> {E(brief["changes"])}</p>
<div class="ft"><span class="m"><a href="{E(brief["link"])}" target="_blank" rel="noopener">{E(brief["source"])}</a>{(", " + E(brief["when"])) if brief.get("when") else ""}</span>
{save_btn(save_id, brief["title"])}</div></div></details>"""


def paras(items):
    return "".join(f"<p>{E(p)}</p>" for p in items)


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
                f'<h3><a href="{E(item.get("link") or "#")}" target="_blank" rel="noopener">{E(item.get("title") or "")}</a></h3>'
                f'<p>{E(item.get("summary") or "")}</p>'
                f'<p class="m"><a href="{E(item.get("link") or "#")}" target="_blank" rel="noopener">Read the official post</a></p>'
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


def render_home(edition):
    date_label = edition["date_label"]
    stories = edition["stories"]
    briefs = edition["briefs"]
    cards = "".join(card(s, i == 0) for i, s in enumerate(stories))
    brief_block = "".join(brief_html(b) for b in briefs)
    takes = [s for s in stories if s.get("take")]
    take_html = ""
    if takes:
        first = takes[0]
        more = "".join(
            f'<figure class="vq"><blockquote id="vq{i}">{E(s["take"])}</blockquote><figcaption><a href="{E(s["url"])}">{E(s["title"])}</a>'
            f'<button class="tb" data-copy="#vq{i}" data-by=" Kunal Mukherjee, kunalai.in">Copy this line</button></figcaption></figure>'
            for i, s in enumerate(takes[1:], 1)
        )
        take_html = f"""<section class="w discovery-section take-section"><div class="discovery-heading"><h2>Kunal’s Take</h2><span class="m">Approved analysis</span></div>
<div class="take-feature"><figure class="vq"><blockquote id="vq0">{E(first["take"])}</blockquote><figcaption><a href="{E(first["url"])}">{E(first["title"])}</a>
<button class="tb" data-copy="#vq0" data-by=" Kunal Mukherjee, kunalai.in">Copy this line</button></figcaption></figure></div>
{"<details class='more-takes'><summary>More perspectives</summary><div class='more-take-list'>" + more + "</div></details>" if more else ""}
</section>"""
    latest = edition.get("latest_issue") or {}
    latest_href = latest.get("href") or "/what-the-ai/"
    body = f"""<div class="discovery-page">
<section class="w discovery-intro"><div class="discovery-hero"><div><h1>A changing world.<br class="mobile-break"> A better informed you.</h1><p>AI and technology. Discover what matters to you.</p></div><a class="personal-link" href="/for-you.html">Make it personal <span aria-hidden="true">→</span></a></div>
<div class="discovery-nav" role="group" aria-label="Filter today's stories by interest">
<button data-int="all" aria-pressed="true">All stories</button><button data-int="careers" aria-pressed="false">Work</button><button data-int="business" aria-pressed="false">Business</button><button data-int="money" aria-pressed="false">Money</button><button data-int="family" aria-pressed="false">Life &amp; family</button></div>
<a id="cont" hidden></a>
<div class="discovery-heading"><div><h2>Worth knowing today</h2><p class="edition-date">{E(date_label)}</p></div><span id="discovery-count" class="m" aria-live="polite">{len(stories)} stories</span></div>
<div class="ss discovery-grid" id="ss">{cards}</div>
<details class="headline-disclosure"><summary><div><b>More headlines</b><span class="m">Quick updates for the curious.</span></div><span class="headline-count" id="discovery-brief-count">{len(briefs)} briefs</span></summary><div id="bs" class="discovery-brief-list">{brief_block}</div></details>
</section>
{render_key_developments(edition.get("key_developments"))}
<section class="w discover-newsletter" aria-label="Newsletter"><div class="newsletter-content"><p class="newsletter-overline">THE SATURDAY NEWSLETTER</p><h2>WHAT THE AI!?</h2><p>One human perspective on an AI world. Think, Learn, Do.</p></div><div class="newsletter-cta"><a class="subscribe-link" href="/what-the-ai/#get">Subscribe free</a><a class="latest-issue" href="{E(latest_href)}">Read the latest issue →</a></div></section>
{take_html}
</div>"""
    html_page = shell(
        "What AI changes for business, work and daily life | kunalai.in",
        "AI and technology news with clear sourcing: what happened, why it matters, and what you can do. Edited in Mumbai by Kunal Mukherjee.",
        SITE + "/",
        body,
        "index",
        date_label,
    )
    write("index.html", html_page)


def render_today(edition, picks):
    date_label = edition["date_label"]
    stories = edition["stories"]
    briefs = edition["briefs"]
    rows = []
    for i, s in enumerate(stories):
        load = "eager" if i == 0 else "lazy"
        prio = ' fetchpriority="high"' if i == 0 else ""
        alt = E(s["title"])
        photo = ""
        if s.get("image"):
            photo = (
                f'<a class="rw-photo" href="{E(s["url"])}" tabindex="-1" aria-hidden="true">'
                f'<img src="{E(s["image"])}" alt="{alt}" width="640" height="400" loading="{load}"{prio}></a>'
            )
        rows.append(f"""<article class="nc rw" data-t="{E(" ".join(s["tags"]))}" data-id="{E(s["url"])}" data-o="{s["order"]}">
{photo}<div class="tx"><p class="k">{E(s["category"])}</p><h2><a href="{E(s["url"])}">{E(s["title"])}</a></h2>
<p class="sl1">{E(s["dek"])}</p><p class="lv"><b>Why it matters.</b> {E(s.get("why") or s["dek"])}</p>
<div class="ft"><span class="m">{s["minutes"]} min read · <a href="{E(s["link"])}" target="_blank" rel="noopener">{E(s["source"])}</a></span>{save_btn(s["url"], s["title"])}</div></div></article>""")
    term = picks.get("term") or {}
    prompt = picks.get("prompt") or {}
    body = f"""<div class="w pg"><h1>Today in AI</h1><p class="deck">Everything for {E(date_label)}: {len(stories)} stories, and {len(briefs)} in brief. Edition date {E(date_label)}.</p></div>
<section class="w front" style="padding-top:22px"><div class="fil" role="group" aria-label="Show stories about"><button data-int="all" aria-pressed="true">All</button><button data-int="careers" aria-pressed="false">Careers</button><button data-int="business" aria-pressed="false">Business</button><button data-int="money" aria-pressed="false">Money</button><button data-int="family" aria-pressed="false">Family</button></div>
<div class="fg"><div class="ss al" id="ss">{"".join(rows)}</div>
<div class="bf"><h2 class="sh">In brief</h2><div id="bs">{"".join(brief_html(b) for b in briefs)}</div></div></div></section>
{render_key_developments(edition.get("key_developments"))}
<section class="sec w"><div class="two"><div><div class="hd"><h2>A term worth knowing</h2></div><h3>{E(term.get("term", "Prompt"))}</h3><p style="margin-top:8px">{E(term.get("def", "A clear instruction you give an AI tool."))}</p></div>
<div><div class="hd"><h2>A prompt to use today</h2></div><p class="m">For {E((prompt.get("for") or "anyone").lower())}</p><p class="an" id="pr" style="margin:10px 0 14px;font-size:16.5px">{E(prompt.get("prompt", "Explain today's most important AI headline in plain English, then list one action I can take."))}</p><button class="bt" data-copy="#pr">Copy the prompt</button></div></div></section>
<section class="band"><div class="w s"><div class="stack"><h2>The week in AI, explained in five minutes</h2><p>What the AI!? is a free newsletter by Kunal Mukherjee, sent every Saturday.</p></div><div class="bts"><a class="bt p" href="https://vadersasaint.substack.com" target="_blank" rel="noopener">Get it by email</a><a class="bt o" href="https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7396425243105329152" target="_blank" rel="noopener">Get it on LinkedIn</a></div></div></section>"""
    page = shell(f"Today in AI, {date_label} | kunalai.in", f"Today in AI for {date_label}: sourced stories and briefs on work, business and daily life.", SITE + "/today.html", body, "today", date_label)
    write("today.html", page)
    write("today/index.html", page.replace(SITE + "/today.html", SITE + "/today/"))


def render_stories(edition):
    stories = edition["stories"]
    date_label = edition["date_label"]
    outdir = ROOT / "stories"
    outdir.mkdir(exist_ok=True)
    keep = set()
    for i, s in enumerate(stories):
        keep.add(s["slug"] + ".html")
        more = [x for x in stories if x["slug"] != s["slug"]][:3]
        more_html = "".join(f'<div class="li"><p class="k">{E(x["category"])}</p><h3><a href="{E(x["url"])}">{E(x["title"])}</a></h3></div>' for x in more)
        analysis = ""
        if s.get("analysis"):
            analysis = (
                '<section class="an" aria-label="Analysis"><h2>Analysis</h2>'
                + "".join(f'<p class="v">{E(p)}</p>' for p in s["analysis"])
                + '<div class="by"><img src="/assets/kunal-mukherjee.jpg" alt="" width="44" height="44"><span><b>Kunal Mukherjee</b>Editor, kunalai.in</span></div></section>'
            )
        todos = "".join(f"<li>{E(t)}</li>" for t in s.get("todo") or [])
        body = f"""<div class="w"><article><div class="pg ah"><p class="k"><a href="/today.html" style="color:inherit;text-decoration:none">{E(s["category"])}</a></p>
<h1>{E(s["title"])}</h1><p class="deck">{E(s["dek"])}</p>
<p class="m">{E(date_label)} · {s["minutes"]} minute read · Source: <a href="{E(s["link"])}" target="_blank" rel="noopener">{E(s["source"])}</a></p>
<div class="svp">{save_btn(s["url"], s["title"])}</div></div>
<div class="ag"><div class="pr">
<figure><img src="{E(s["image"])}" alt="{E(s.get("image_alt") or s["title"])}" width="627" height="418" style="width:100%;border-radius:10px"><figcaption class="m">{E(s.get("image_credit") or "Photo")}{(" · " + E(s["image_license"])) if s.get("image_license") else ""}{(' · <a href="' + E(s["image_landing"]) + '" target="_blank" rel="noopener">Source</a>') if s.get("image_landing") else ""}</figcaption></figure>
<h2 id="q1">What happened</h2>{paras(s.get("happened") or [])}
<h2 id="q2">Why it matters</h2>{paras(s.get("matters") or [])}
<h2 id="q3">How it affects you</h2>{paras(s.get("affects") or [])}
<h2 id="q4">What you can do</h2><ol>{todos}</ol>
{analysis}
<div class="dk"><div><b>Give to AI</b>{E(s.get("give_ai") or "")}</div><div><b>Keep for yourself</b>{E(s.get("keep") or "")}</div></div>
<p class="srcs">Source: <a href="{E(s["link"])}" target="_blank" rel="noopener">{E(s["source"])}</a>. Every story on kunalai.in links to its original publisher.</p>
</div><aside class="as"><div class="hd"><h2 style="font-size:24px">More from today</h2></div>{more_html}</aside></div></article></div>"""
        page = shell(f'{s["title"]} | kunalai.in', s["dek"], SITE + s["url"], body, "story", date_label)
        page = page.replace('data-page="story"', f'data-page="story" data-save="{E(s["url"])}"')
        write(f"stories/{s['slug']}.html", page)
    for old in outdir.glob("*.html"):
        if old.name not in keep:
            old.unlink()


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

    # About — facts from the live About page
    about = f"""<div class="w pg"><div class="ed"><img src="/assets/kunal-mukherjee.jpg" alt="Kunal Mukherjee" width="400" height="400"><div class="stack"><h1>Kunal Mukherjee</h1><p class="deck">Human + AI strategist and business builder. Editor of kunalai.in. Mumbai, India.</p></div></div></div>
<section class="w" style="margin-top:44px"><div class="two a"><div class="pr"><p>Kunal Mukherjee is a Human + AI strategist and business builder, creator of The Human Line by Kunal Mukherjee and writer of What the AI!? by Kunal Mukherjee.</p>
<p>He spent 20+ years building brands and businesses in Indian media, technology and consumer companies, including Disney, UTV and Zoom TV.</p>
<p>The Human Line by Kunal Mukherjee is a framework for deciding what AI should do, what humans should do, and where they work together. The sign-off is Draw the line.</p></div>
<div class="an"><p class="h">What I believe</p><p class="v">AI should make humans more capable, not merely more efficient.</p><p class="v">AI can do the work. You still own the call.</p></div></div></section>
<section class="sec w"><div class="two a"><div><div class="hd"><h2>Career</h2></div><ul class="cv">
<li><time>2024</time><span><b>GIFT City</b>Head of Marketing, June to October</span></li>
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
</div></div></section>"""
    about_page = shell("About Kunal Mukherjee | kunalai.in", "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai. 20+ years across media and startups, including Disney, UTV and Zoom TV.", SITE + "/about/", about, "about", date_label)
    write("about/index.html", about_page)
    write("about.html", about_page.replace(SITE + "/about/", SITE + "/about.html"))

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

    # Newsletter archive in v5.4 layout, keep /what-the-ai/ as canonical
    latest = issues[0] if issues else None
    latest_html = ""
    if latest:
        href = latest.get("external") or f"/newsletter/{latest['slug']}.html"
        latest_html = f'<section class="w" style="margin-top:44px"><a class="an lt" href="{E(href)}"><span class="k">Latest issue, {latest["date"].day} {latest["date"].strftime("%B %Y")}</span><b>{E(latest["title"])}</b><span class="deck">{E(latest.get("summary") or "")}</span><span class="rd">Read the latest issue</span></a></section>'
    archive = []
    for it in issues:
        href = it.get("external") or f"/newsletter/{it['slug']}.html"
        tgt = ' target="_blank" rel="noopener"' if it.get("external") else ""
        archive.append(f'<a href="{E(href)}"{tgt}><span>{it["no"]}</span><span><b>{E(it["title"])}</b><span class="m">{E(it.get("summary") or "")}</span><span class="m">{it["date"].day} {it["date"].strftime("%B %Y")}</span></span></a>')
    news = f"""<div class="w pg" id="get"><h1>What the AI!?</h1><p class="deck">A weekly newsletter by Kunal Mukherjee on what AI changes for people, brands and businesses. Five minutes, every Saturday, free.</p>
<div class="bts" style="margin-top:24px"><a class="bt p" href="https://vadersasaint.substack.com" target="_blank" rel="noopener">Get it by email</a><a class="bt" href="https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7396425243105329152" target="_blank" rel="noopener">Get it on LinkedIn</a></div></div>
{latest_html}
<section class="sec w"><div class="hd"><h2>Every issue</h2><p class="m">{len(issues)} so far</p></div><div class="is">{"".join(archive)}</div></section>"""
    news_page = shell("What the AI!? by Kunal Mukherjee", "What the AI!? by Kunal Mukherjee is a weekly newsletter on practical AI for people, brands and businesses.", SITE + "/what-the-ai/", news, "newsletter", date_label)
    write("what-the-ai/index.html", news_page)
    write("newsletter.html", news_page.replace(SITE + "/what-the-ai/", SITE + "/newsletter.html"))

    # HTML issue pages for local markdown issues; LinkedIn issues get a local landing page
    for it in issues:
        slug = it.get("slug") or slugify(it["title"])
        href = it.get("external") or f"/newsletter/{slug}.html"
        body_html = it.get("html") or f'<p>{E(it.get("summary") or "")}</p><p><a class="bt" href="{E(href)}" target="_blank" rel="noopener">Read this issue on LinkedIn</a></p>'
        issue_body = f"""<div class="w"><div class="pg ah"><p class="k"><a href="/what-the-ai/" style="color:inherit;text-decoration:none">What the AI!?, issue {it["no"]}</a></p>
<h1>{E(it["title"])}</h1><p class="deck">{E(it.get("summary") or "")}</p>
<div class="by"><img src="/assets/kunal-mukherjee.jpg" alt="" width="44" height="44"><span><b>Kunal Mukherjee</b>{it["date"].day} {it["date"].strftime("%B %Y")}</span></div></div>
<div class="pr">{body_html}</div></div>"""
        write(f"newsletter/{slug}.html", shell(f'{it["title"]} | What the AI!?', it.get("summary") or it["title"], f"{SITE}/newsletter/{slug}.html", issue_body, "newsletter", date_label))

    approve = """<div class="w pg"><p class="k">Editor workflow</p><h1 style="margin-top:8px">How you would approve each day</h1>
<p class="deck">Nothing appears under your name until you approve it. Put approved analysis in data/approved_analysis.json. If that file is missing, the day’s news still publishes without personal analysis.</p></div>
<section class="w s2"><ol class="nl big3"><li><b>6 AM IST.</b> The day’s news is gathered from the feeds.</li><li><b>Then.</b> Story pages and the Discover homepage are rebuilt.</li><li><b>You.</b> Approve analysis drafts into data/approved_analysis.json.</li><li><b>Readers.</b> Approved analysis appears under Kunal Mukherjee.</li></ol></section>"""
    write("approve.html", shell("Approve today’s analysis | kunalai.in", "How approved analysis is added to the daily edition.", SITE + "/approve.html", approve, "about", date_label))


def write_index(edition, issues):
    ix = []
    for s in edition["stories"]:
        ix.append({"u": s["url"], "t": s["title"], "k": "Story", "d": s["dek"], "s": " ".join([s["title"], s["dek"], s.get("why", ""), s["source"]]).lower()})
    for b in edition["briefs"]:
        ix.append({"u": f"/today.html#{b['id']}", "t": b["title"], "k": "In brief", "d": b["kicker"], "s": (b["title"] + " " + b["summary"]).lower()})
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
        ix.append({"u": href, "t": it["title"], "k": "Newsletter", "d": f"Issue {it['no']}", "s": (it["title"] + " " + (it.get("summary") or "")).lower()})
    for u, t, k, d in [
        ("/work.html", "Future of Work", "Page", "What AI is changing in ten professional roles."),
        ("/human-line.html", "The Human Line by Kunal Mukherjee", "Tool", "A framework for deciding what AI should do, what humans should do, and where they work together."),
        ("/job-score.html", "Score your job", "Tool", "Ten questions on how you spend your week."),
        ("/check.html", "The Human Line Check", "Tool", "Map your team’s human and AI responsibilities."),
        ("/brain-gym.html", "The 10-Minute Brain Gym", "Tool", "Seven ten-minute exercises."),
        ("/buffett.html", "The Buffett Check", "Tool", "Test a money decision against seven principles."),
        ("/work-wrapped.html", "Work Wrapped", "Tool", "Your year at work in six lines."),
        ("/course.html", "Prompting in 20 steps", "Guide", "From a first question to a template you can reuse."),
        ("/what-the-ai/", "What the AI!? newsletter", "Page", "A weekly newsletter by Kunal Mukherjee."),
        ("/about/", "About Kunal Mukherjee", "Page", "Human + AI strategist and business builder in Mumbai."),
        ("/tools.html", "Free Tools", "Page", "Free tools for work, thinking, money and family."),
        ("/prompts.html", "Prompts", "Prompts", "Prompt Packs and everyday prompts."),
        ("/learn/", "Learn", "Guide", "Learn AI on work you already have to do."),
        ("/privacy.html", "Privacy", "Page", "What this site collects, and why."),
        ("/saved.html", "Saved", "Page", "Stories saved on this device."),
        ("/for-you.html", "For you", "Page", "Today’s briefing for your role."),
    ]:
        ix.append({"u": u, "t": t, "k": k, "d": d, "s": (t + " " + d).lower()})
    write("ix.js", "window.IX=" + json.dumps(ix, ensure_ascii=False) + ";\n")
    write("data/ix.json", json.dumps(ix, ensure_ascii=False, indent=1))


PAGE_META = {
    "tools": ("Free Tools | kunalai.in", "Free tools by Kunal Mukherjee for work, thinking, money and family.", "/tools.html", "tools"),
    "human-line": ("The Human Line by Kunal Mukherjee | kunalai.in", "Score a task and decide what to hand to AI, what to share, and what to keep.", "/human-line.html", "tools"),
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
        "human-line/index.html": "/human-line.html",
        "jobs/index.html": "/job-score.html",
        "check/index.html": "/check.html",
        "brain-gym/index.html": "/brain-gym.html",
        "work-wrapped/index.html": "/work-wrapped.html",
        "learn/think-like-buffett/index.html": "/buffett.html",
    }
    for path, target in redirects.items():
        write(path, f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{SITE}{target}"><title>Redirecting | kunalai.in</title>
<script>location.replace({json.dumps(target)});</script></head>
<body><p><a href="{target}">Continue</a></p></body></html>
""")


def build_v54(news, picks, issues, today, developments=None):
    features, briefs = pick_edition(news)
    if not features:
        # keep yesterday if present
        prev = load_json(ROOT / "data" / "edition.json", {})
        if prev.get("stories"):
            print("no fresh news; rebuilding pages from the last edition")
            stories, brief_out = prev["stories"], prev.get("briefs") or []
            if any(not str(s.get("image", "")).startswith("/assets/daily/") for s in stories):
                from image_match import attach_images
                stories = attach_images(stories, today)
        else:
            stories, brief_out = [], []
    else:
        stories, brief_out = synthesise(features, briefs, today)
        stories = attach_analysis(stories, today)
        from image_match import attach_images
        stories = attach_images(stories, today)
    latest = None
    if issues:
        it = issues[0]
        latest = {"href": f"/newsletter/{it.get('slug') or slugify(it['title'])}.html", "title": it["title"]}
    edition = {
        "date": today.isoformat(),
        "date_label": nice_date(today),
        "stories": stories,
        "briefs": brief_out,
        "latest_issue": latest,
        "key_developments": developments or load_json(ROOT / "data" / "daily.json", {}).get("key_developments") or {},
    }
    write("data/edition.json", json.dumps(edition, ensure_ascii=False, indent=1, default=str))
    render_home(edition)
    render_today(edition, picks or {})
    render_stories(edition)
    render_for_you(edition)
    render_static(edition, issues)
    emit_v54_tools(edition)
    write_index(edition, issues)
    kd = edition.get("key_developments") or {}
    kd_counts = ", ".join(
        f"{(kd.get('tabs') or {}).get(tab_id, {}).get('label', tab_id)} {len(((kd.get('tabs') or {}).get(tab_id) or {}).get('items') or [])}"
        for tab_id, _ in KD_TABS
    )
    print(f"v5.4 edition {today}: {len(stories)} stories, {len(brief_out)} briefs; key developments: {kd_counts}")
    return edition
