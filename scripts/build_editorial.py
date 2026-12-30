#!/usr/bin/env python3
"""Generate the editorial front page, beats, stories, trust pages, redirects, sitemap extras."""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from story_io import (  # noqa: E402
    all_corrections, load_corrections, published_stories, story_url,
)

SITE = "https://kunalai.in"
E = html.escape
BIO = (
    "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. "
    "Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter "
    "What the AI!? on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee."
)
STRAP = "AI is changing the world. Understand what it means for yours."
PROMISE = "AI is changing the world. We explain what matters, what it means for you, and what you can do about it."
FUNCTIONAL = "The few AI developments that matter, interpreted through jobs, money, businesses, marketing and daily life."
PERSON_LD = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Person",
            "@id": "https://kunalai.in/#kunal",
            "name": "Kunal Mukherjee",
            "jobTitle": "Human + AI strategist and business builder",
            "description": BIO,
            "url": "https://kunalai.in/about/",
            "email": "mailto:kunalai.in@gmail.com",
            "image": "https://kunalai.in/assets/kunal-mukherjee.jpg",
            "address": {"@type": "PostalAddress", "addressLocality": "Mumbai", "addressCountry": "IN"},
            "sameAs": [
                "https://www.linkedin.com/in/kunal--mukherjee/",
                "https://x.com/mukherjee_kunal",
                "https://www.youtube.com/@whattheai2027",
                "https://www.instagram.com/whattheai2027/",
                "https://vadersasaint.substack.com",
            ],
        },
        {
            "@type": "WebSite",
            "@id": "https://kunalai.in/#site",
            "url": "https://kunalai.in/",
            "name": "kunalai.in",
            "description": STRAP,
            "inLanguage": "en-IN",
            "publisher": {"@id": "https://kunalai.in/#kunal"},
            "author": {"@id": "https://kunalai.in/#kunal"},
        },
    ],
}
NAV = [
    ("Work & Money", "/work-money/", "work-money"),
    ("Brands & Business", "/brands-business/", "brands-business"),
    ("Life & Trust", "/life-trust/", "life-trust"),
    ("Tools", "/tools/", "tools"),
    ("Newsletter", "/newsletter/", "newsletter"),
]
BEAT_LABEL = {
    "work-money": "Work & Money",
    "brands-business": "Brands & Business",
    "life-trust": "Life & Trust",
}
LENS_LABEL = {"opportunity": "Opportunity", "caution": "Measured caution"}


IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def parse_when(value):
    if not value:
        return None
    text = str(value).strip()
    try:
        if len(text) == 10:
            return dt.datetime.fromisoformat(text).replace(tzinfo=IST)
        return dt.datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(IST)
    except ValueError:
        return None


def nice_date(value):
    when = parse_when(value)
    if not when:
        return E(str(value or ""))
    return f"{when.day} {when.strftime('%B %Y')}"


def nice_datetime(value):
    when = parse_when(value)
    if not when:
        return E(str(value or ""))
    if len(str(value).strip()) == 10:
        return nice_date(value)
    hour = when.strftime("%I").lstrip("0") or "12"
    return f"{when.day} {when.strftime('%B %Y')}, {hour}:{when.strftime('%M')} {when.strftime('%p')} IST"


def time_html(value, with_time=False):
    iso = str(value or "").strip()
    shown = nice_datetime(value) if with_time else nice_date(value)
    if not iso:
        return shown
    return f'<time datetime="{E(iso)}">{shown}</time>'


def md_to_html(text: str) -> str:
    try:
        import markdown
        return markdown.markdown(text, extensions=["extra"])
    except Exception:
        parts = []
        for block in re.split(r"\n\s*\n", text.strip()):
            if block.startswith("## "):
                parts.append(f"<h2>{E(block[3:])}</h2>")
            else:
                parts.append(f"<p>{E(block)}</p>")
        return "\n".join(parts)


def shell(title, description, canonical, body, current="", extra_ld=None, og_type="website"):
    nav = []
    for label, href, key in NAV:
        cur = ' aria-current="page"' if key == current else ""
        nav.append(f'<li><a href="{href}"{cur}>{E(label)}</a></li>')
    if extra_ld and "@graph" not in extra_ld:
        ld = {"@context": "https://schema.org", "@graph": PERSON_LD["@graph"] + [extra_ld]}
    else:
        ld = extra_ld or PERSON_LD
    return f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{E(canonical)}">
<meta name="theme-color" content="#185B42">
<meta name="author" content="Kunal Mukherjee">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{E(canonical)}">
<meta property="og:image" content="https://kunalai.in/og-image.png">
<meta property="og:type" content="{E(og_type)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml">
<link rel="author" href="https://kunalai.in/about/">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">
<link rel="preload" href="/assets/fonts/source-serif-4.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/libre-franklin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/editorial.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="logo" href="/" aria-label="kunalai.in home">kunalai<span>.in</span></a>
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-menu">Menu</button>
    <nav class="site-nav" aria-label="Main">
      <ul class="site-menu" id="site-menu">
        {''.join(nav)}
        <li><a class="nav-cta" href="/newsletter/#subscribe" data-newsletter>Subscribe</a></li>
      </ul>
    </nav>
  </div>
</header>
<div class="strap"><div class="wrap">{E(STRAP)}</div></div>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
  <p>{E(FUNCTIONAL)}</p>
  <div class="links">
    <a href="/standards/">Standards</a>
    <a href="/corrections/">Corrections</a>
    <a href="/about/">About Kunal</a>
    <a href="/conversations/">Conversations</a>
    <a href="/learn/">Learn</a>
    <a href="/tools/">Tools</a>
    <a href="/privacy.html">Privacy</a>
  </div>
  <p>What the AI!? by Kunal Mukherjee. The Human Line by Kunal Mukherjee.</p>
</div></footer>
<script src="/editorial.js" defer></script>
<script src="/kai-analytics.js" defer></script>
</body>
</html>
"""


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def pick_lead(stories):
    leads = [s for s in stories if s.get("homepage_lead")]
    if leads:
        return leads[0]
    analyses = [s for s in stories if s.get("type") == "analysis"]
    return (analyses or stories)[0]


def card(story, show_thumb=True):
    beat = story.get("beat")
    lens = story.get("lens")
    stat = story.get("proof_stat") or LENS_LABEL.get(lens, "")
    thumb = ""
    if show_thumb:
        thumb = f'<div class="thumb"><span>{E(BEAT_LABEL.get(beat, beat))}</span><b>{E(stat)}</b></div>'
    return f"""<article class="card" data-beat="{E(beat)}" data-lens="{E(lens)}">
{thumb}
<span class="pill {E(lens)}">{E(LENS_LABEL.get(lens, lens))}</span>
<span class="pill">{E(BEAT_LABEL.get(beat, beat))}</span>
<h3><a href="{story_url(story)}">{E(story['headline'])}</a></h3>
<p class="meta">Published {time_html(story.get('published_at_ist'))} · Updated {time_html(story.get('updated_at'), with_time=True)}</p>
<p>{E(story.get('takeaway') or story.get('dek') or '')}</p>
</article>"""


def homepage(stories):
    lead = pick_lead(stories)
    preferred = [
        "ilo-one-in-four-workers-genai-exposure",
        "ai-generated-advertising-trust-gap-disclosure",
        "family-scam-response-plan-verify-before-you-pay",
    ]
    by_slug = {s["canonical_slug"]: s for s in stories}
    top3 = [by_slug[slug] for slug in preferred if slug in by_slug and slug != lead["canonical_slug"]]
    if len(top3) < 3:
        for story in stories:
            if story["id"] != lead["id"] and story not in top3:
                top3.append(story)
            if len(top3) == 3:
                break
    brands = [s for s in stories if s.get("beat") == "brands-business"][:3]
    rest = [s for s in stories if s.get("beat") in {"work-money", "life-trust"} and s["id"] != lead["id"]][:3]
    said = next((s for s in stories if s.get("quote_exact")), lead)
    proof_stat = lead.get("proof_stat") or "₹5L"
    proof_label = lead.get("proof_label") or "Proof point"
    proof_note = lead.get("proof_note") or lead.get("takeaway")
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
    body = f"""
<section class="wrap lead" aria-labelledby="lead-h">
  <div class="lead-copy">
    <p class="kicker">Worth your attention</p>
    <p class="meta">{nice_date(today.isoformat())} · Daily edition</p>
    <h1 id="lead-h"><a href="{story_url(lead)}" data-lead>{E(lead['headline'])}</a></h1>
    <p class="lead-dek">{E(lead['dek'])}</p>
    <div class="takeaway"><b>What you can do:</b> {E(lead['takeaway'])}</div>
    <p><a class="btn" href="{story_url(lead)}" data-lead>Read the analysis</a></p>
  </div>
  <aside class="proof" aria-label="Proof point">
    <div class="label">{E(proof_label)}</div>
    <div class="stat">{E(proof_stat)}</div>
    <small>{E(proof_note)}</small>
  </aside>
  <div class="steps" aria-hidden="true"><span>1 See</span><span>2 Understand</span><span>3 Act</span><span>4 Explore</span></div>
</section>
<section class="wrap section" data-filter-root>
  <div class="section-head"><h2>What else matters</h2><p class="filter-note">One takeaway on every card.</p></div>
  <div class="chips" role="group" aria-label="Filter by beat">
    <button type="button" data-filter="beat" data-value="all" aria-pressed="true">All</button>
    <button type="button" data-filter="beat" data-value="work-money" aria-pressed="false">Work &amp; money</button>
    <button type="button" data-filter="beat" data-value="brands-business" aria-pressed="false">Brands &amp; business</button>
    <button type="button" data-filter="beat" data-value="life-trust" aria-pressed="false">Life &amp; trust</button>
  </div>
  <div class="cards">{''.join(card(s) for s in top3)}</div>
</section>
<section class="wrap section">
  <h2>What someone said</h2>
  <div class="said">
    <blockquote>“{E(said.get('quote_exact') or said.get('dek'))}”</blockquote>
    <div>
      <p class="meta">{E(said.get('attribution') or 'Source')} · {nice_date(said.get('source_pubdate'))}</p>
      <p>{E(said.get('why_it_matters'))}</p>
      <p><a href="{(said.get('original_source_urls') or ['#'])[0]}" rel="noopener">Original source</a> · <a href="{story_url(said)}">Our note</a></p>
    </div>
  </div>
</section>
<section class="wrap section" data-filter-root>
  <div class="section-head"><h2>Brands &amp; Business</h2><a href="/brands-business/" data-beat-link>Beat archive</a></div>
  <div class="chips" role="group" aria-label="Filter Brands and Business by lens">
    <button type="button" data-filter="lens" data-value="all" aria-pressed="true">All</button>
    <button type="button" data-filter="lens" data-value="opportunity" aria-pressed="false">Opportunity</button>
    <button type="button" data-filter="lens" data-value="caution" aria-pressed="false">Measured caution</button>
  </div>
  <div class="beat-row">{''.join(card(s, False) for s in brands)}</div>
</section>
<section class="wrap section" data-filter-root>
  <div class="section-head"><h2>Work, Money &amp; Life</h2><a href="/work-money/" data-beat-link>Work &amp; Money</a> · <a href="/life-trust/" data-beat-link>Life &amp; Trust</a></div>
  <div class="chips" role="group" aria-label="Filter Work, Money and Life by lens">
    <button type="button" data-filter="lens" data-value="all" aria-pressed="true">All</button>
    <button type="button" data-filter="lens" data-value="opportunity" aria-pressed="false">Opportunity</button>
    <button type="button" data-filter="lens" data-value="caution" aria-pressed="false">Measured caution</button>
  </div>
  <div class="beat-row">{''.join(card(s, False) for s in rest)}</div>
</section>
<section class="wrap newsletter" id="newsletter">
  <div>
    <p class="kicker">WHAT THE AI!?</p>
    <h2>One important idea every Saturday</h2>
    <p>The week’s changes, explained with a human point of view.</p>
  </div>
  <a class="btn" href="/newsletter/#subscribe" data-newsletter>See the newsletter</a>
</section>
<p class="wrap tools-link"><a href="/tools/">A few useful tools</a> · <a href="/learn/">Learn</a></p>
"""
    write(ROOT / "index.html", shell(
        f"{STRAP} | kunalai.in",
        PROMISE,
        f"{SITE}/",
        body,
        current="home",
    ))


def beat_page(stories, beat, title, dek):
    items = [s for s in stories if s.get("beat") == beat]
    evergreen = [s for s in items if s.get("evergreen")]
    body = f"""
<section class="wrap beat-hero">
  <p class="kicker">{E(title)}</p>
  <h1>{E(title)}</h1>
  <p class="dek">{E(dek)}</p>
</section>
<section class="wrap section" data-filter-root>
  <div class="chips" role="group" aria-label="Filter by lens">
    <button type="button" data-filter="lens" data-value="all" aria-pressed="true">All</button>
    <button type="button" data-filter="lens" data-value="opportunity" aria-pressed="false">Opportunity</button>
    <button type="button" data-filter="lens" data-value="caution" aria-pressed="false">Measured caution</button>
  </div>
  <div class="cards">{''.join(card(s) for s in items)}</div>
</section>
<section class="wrap section">
  <h2>Evergreen guides</h2>
  <div class="cards">{''.join(card(s, False) for s in evergreen) or '<p>Guides will appear here as they are published.</p>'}</div>
</section>
"""
    write(ROOT / beat / "index.html", shell(f"{title} | kunalai.in", dek, f"{SITE}/{beat}/", body, current=beat))


def story_page(story):
    corrections = load_corrections(story["id"]) or story.get("corrections") or []
    if corrections:
        corr_html = "<ul>" + "".join(
            f"<li>{time_html(c.get('at'), with_time=True)} {E(c.get('note',''))}</li>" for c in corrections
        ) + "</ul>"
    else:
        corr_html = "<p>None.</p>"
    sources = "".join(
        f'<li><a href="{E(url)}" rel="noopener">{E(url)}</a></li>'
        for url in story.get("original_source_urls") or []
    )
    grade = story.get("evidence_status")
    grade_note = {
        "A": "Primary source plus independent corroboration, or an official primary source.",
        "B": "Primary source only. Treat company or institutional claims as attributed.",
        "C": "Unverified. Not for publication.",
    }.get(grade, "")
    ld = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "headline": story["headline"],
        "description": story.get("seo_description") or story.get("dek"),
        "datePublished": story.get("published_at_ist"),
        "dateModified": story.get("updated_at"),
        "author": {"@id": "https://kunalai.in/#kunal"},
        "publisher": {"@id": "https://kunalai.in/#kunal"},
        "mainEntityOfPage": f"{SITE}{story_url(story)}",
        "image": story.get("og_image") or f"{SITE}/og-image.png",
        "isAccessibleForFree": True,
    }
    body = f"""
<article class="wrap article">
  <p class="kicker">{E(BEAT_LABEL.get(story.get('beat'), ''))} · {E(story.get('type'))}</p>
  <div class="measure">
    <h1>{E(story['headline'])}</h1>
    <p class="dek">{E(story['dek'])}</p>
    <p class="meta">Published {time_html(story.get('published_at_ist'))} · Updated {time_html(story.get('updated_at'), with_time=True)} · Kunal Mukherjee · Evidence grade {E(grade)}</p>
    <p class="meta">{E(grade_note)}</p>
    <p><span class="pill {E(story.get('lens'))}">{E(LENS_LABEL.get(story.get('lens'), ''))}</span> <span class="pill">{E(BEAT_LABEL.get(story.get('beat'), ''))}</span></p>
    {md_to_html(story.get('_body') or '')}
    <h2>Evidence grade</h2>
    <p>Grade {E(grade)}. {E(grade_note)}</p>
    <h2>Sources</h2>
    <ol class="evidence">{sources}</ol>
    <h2 id="corrections">Corrections</h2>
    {corr_html}
    <p class="meta">Seen a mistake? Write to <a href="mailto:kunalai.in@gmail.com?subject=Correction">kunalai.in@gmail.com</a>. Every fix is listed on <a href="/corrections/">Corrections</a>.</p>
  </div>
</article>
"""
    html_page = shell(
        story.get("seo_title") or story["headline"],
        story.get("seo_description") or story["dek"],
        f"{SITE}{story_url(story)}",
        body,
        extra_ld=ld,
        og_type="article",
    )
    write(ROOT / "stories" / story["canonical_slug"] / "index.html", html_page)
    # Keep a .html alias for older sharing patterns.
    write(ROOT / "stories" / f"{story['canonical_slug']}.html", redirect_page(
        f"{SITE}{story_url(story)}", story_url(story), story["headline"]
    ))


def redirect_page(canonical, target, title):
    return f"""<!doctype html>
<html lang="en-IN"><head>
<meta charset="utf-8">
<title>{E(title)}</title>
<link rel="canonical" href="{E(canonical)}">
<meta http-equiv="refresh" content="0; url={E(target)}">
<script>location.replace({json.dumps(target)});</script>
</head>
<body><p>This page has moved to <a href="{E(target)}">{E(target)}</a>.</p></body></html>
"""


def conversations(stories):
    items = [s for s in stories if s.get("quote_exact")]
    blocks = []
    for s in items:
        blocks.append(f"""<article class="card">
<p class="kicker">{E(s.get('attribution') or 'Attributed claim')}</p>
<blockquote>“{E(s['quote_exact'])}”</blockquote>
<p class="meta">{nice_date(s.get('source_pubdate'))} · {E(s.get('timestamp') or 'Written statement')}</p>
<p>{E(s.get('why_it_matters'))}</p>
<p><a href="{(s.get('original_source_urls') or ['#'])[0]}" rel="noopener">Original source</a> · <a href="{story_url(s)}">Context</a></p>
</article>""")
    body = f"""
<section class="wrap beat-hero">
  <h1>Conversations</h1>
  <p class="dek">Important things people and institutions said, with the original source, date and context.</p>
</section>
<section class="wrap section"><div class="cards">{''.join(blocks) or '<p>No attributed claims are published yet.</p>'}</div></section>
"""
    write(ROOT / "conversations" / "index.html", shell(
        "Conversations | kunalai.in",
        "Attributed claims with original sources, dates and context.",
        f"{SITE}/conversations/",
        body,
    ))


def newsletter_archive():
    issues = []
    for path in sorted((ROOT / "newsletter").glob("*.md")):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        title = path.stem
        date = ""
        summary = ""
        if text.startswith("---"):
            meta = text.split("---", 2)[1]
            for line in meta.splitlines():
                if line.startswith("title:"):
                    title = line.split(":", 1)[1].strip()
                if line.startswith("date:"):
                    date = line.split(":", 1)[1].strip()
                if line.startswith("summary:"):
                    summary = line.split(":", 1)[1].strip()
        issues.append({"title": title, "date": date, "summary": summary, "slug": path.stem})
    issues.sort(key=lambda i: i["date"], reverse=True)
    rows = []
    for i, issue in enumerate(issues, 1):
        rows.append(
            f'<a href="/newsletter/{E(issue["slug"])}.html"><span>{i}</span><span><b>{E(issue["title"])}</b>'
            f'<br><span class="meta">{E(issue["date"])} · {E(issue["summary"])}</span></span></a>'
        )
    body = f"""
<section class="wrap beat-hero" id="subscribe">
  <p class="kicker">WHAT THE AI!?</p>
  <h1>One important idea every Saturday</h1>
  <p class="dek">What the AI!? by Kunal Mukherjee. The week’s changes, explained with a human point of view.</p>
  <p><a class="btn" href="https://vadersasaint.substack.com" data-newsletter rel="noopener">Get it by email</a>
  <a class="btn secondary" href="https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7396425243105329152" data-newsletter rel="noopener">Get it on LinkedIn</a></p>
</section>
<section class="wrap section">
  <h2>Archive</h2>
  <div class="archive">{''.join(rows)}</div>
</section>
"""
    write(ROOT / "newsletter" / "index.html", shell(
        "What the AI!? by Kunal Mukherjee",
        "Saturday editions of What the AI!? by Kunal Mukherjee.",
        f"{SITE}/newsletter/",
        body,
        current="newsletter",
    ))


def tools_page():
    body = """
<section class="wrap beat-hero">
  <h1>Tools</h1>
  <p class="dek">A short list of useful tools and prompts. The full library stays available, without crowding the front page.</p>
</section>
<section class="wrap section">
  <div class="cards">
    <article class="card"><h3><a href="/human-line.html">The Human Line by Kunal Mukherjee</a></h3><p>Decide what AI should do, what a person should do, and where they work together.</p></article>
    <article class="card"><h3><a href="/check.html">The Human Line Check</a></h3><p>A short check for a team’s human and AI responsibilities.</p></article>
    <article class="card"><h3><a href="/job-score.html">Score your job</a></h3><p>Map tasks, not just a job title.</p></article>
    <article class="card"><h3><a href="/tools.html">All free tools</a></h3><p>The existing tools directory, kept at its current address as well.</p></article>
    <article class="card"><h3><a href="/learn/">Learn</a></h3><p>Hands-on practice on work you already have to do.</p></article>
    <article class="card"><h3><a href="/prompt-packs/">Prompt Packs</a></h3><p>Grouped prompts for real tasks.</p></article>
  </div>
</section>
"""
    write(ROOT / "tools" / "index.html", shell("Tools | kunalai.in", "Useful tools and prompts.", f"{SITE}/tools/", body, current="tools"))


def about_page():
    timeline = """
<li><time>2024</time><span><b>GIFT City</b> Head of Marketing (Jun 2024 – Oct 2024)</span></li>
<li><time>2023 to 2024</time><span><b>Ikonz Studios</b> Head of Business Development</span></li>
<li><time>2021 to 2023</time><span><b>Kool Kanya</b> Chief Operating Officer</span></li>
<li><time>2020 to 2021</time><span><b>MomsKnowBest</b> Co-founder</span></li>
<li><time>2018 to 2020</time><span><b>TotallyAwesome</b> Country Director, India</span></li>
<li><time>2017 to 2018</time><span><b>K&amp;U Designer Wear</b> Chief Operating Officer</span></li>
<li><time>2017</time><span><b>Emotix</b> VP Product and Go-to-Market</span></li>
<li><time>2013 to 2017</time><span><b>The Walt Disney Company (Disney Interactive)</b> Head of Brand Marketing and Business Development</span></li>
<li><time>2009 to 2013</time><span><b>UTV</b> Head of Marketing, then VP</span></li>
<li><time>2006 to 2009</time><span><b>Zoom TV</b> Head of Marketing</span></li>
<li><time>2004 to 2006</time><span><b>TAM Media Research</b> Group Brand Manager</span></li>
"""
    body = f"""
<section class="wrap beat-hero">
  <p class="kicker">About</p>
  <h1>Kunal Mukherjee</h1>
  <p class="dek">{E(BIO)}</p>
  <p>He has 22 years across media, technology, AI, and startup ecosystems.</p>
</section>
<section class="wrap section">
  <h2>Career</h2>
  <ul>{timeline}</ul>
  <p>VP Product and Go-to-Market at Emotix. Career also includes UTV and Zoom TV.</p>
  <p><a href="/contact/">Work with Kunal</a></p>
</section>
"""
    write(ROOT / "about" / "index.html", shell("About Kunal Mukherjee | kunalai.in", BIO, f"{SITE}/about/", body))


def standards_page():
    body = f"""
<section class="wrap article"><div class="measure">
  <h1>Standards</h1>
  <p class="dek">{E(PROMISE)}</p>
  <h2>What this site is</h2>
  <p>kunalai.in is consumer-first AI journalism. It is not a tech blog, a release-note mirror, a prompt directory or a personal portfolio. Kunal Mukherjee is the author and interpreter.</p>
  <h2>Evidence grades</h2>
  <p><b>A:</b> Primary source plus independent corroboration, or an official primary source. <b>B:</b> Primary source only, labeled as a company or institutional claim. <b>C:</b> Unverified. Never published.</p>
  <h2>The fear test</h2>
  <ol>
    <li>What actually happened?</li>
    <li>Is the consequence material?</li>
    <li>What is the counterweight?</li>
    <li>What is the action?</li>
    <li>What would change our mind?</li>
  </ol>
  <p>We do not publish framings such as “your money is next” or “jobs are gone” without proof.</p>
  <h2>How AI is used</h2>
  <p>The daily newsroom captures public feeds, scores candidates and drafts from the linked sources. Grade C items stay unpublished. Financial, health, legal or security claims publish only at grade A, or from an official primary source. If the writing model is unavailable, the run publishes nothing new and the last good stories stay on the site. Draft social packages are written as files and are not posted automatically.</p>
  <h2>Corrections</h2>
  <p>Fixes appear on the story and on <a href="/corrections/">the corrections page</a>.</p>
</div></section>
"""
    write(ROOT / "standards" / "index.html", shell("Standards | kunalai.in", "How kunalai.in reports, grades evidence and corrects mistakes.", f"{SITE}/standards/", body))


def corrections_page():
    rows = all_corrections()
    if rows:
        items = "".join(
            f"<li><b>{E(r.get('story_id',''))}</b> · {time_html(r.get('at'), with_time=True)}<br>{E(r.get('note',''))}</li>"
            for r in rows
        )
        listing = f"<ul>{items}</ul>"
    else:
        listing = "<p>No corrections so far.</p>"
    body = f"""
<section class="wrap article"><div class="measure">
  <h1>Corrections</h1>
  <p class="dek">We fix errors on the story, with the date, and list every fix here.</p>
  {listing}
  <p>Seen a mistake? Write to <a href="mailto:kunalai.in@gmail.com?subject=Correction">kunalai.in@gmail.com</a>.</p>
</div></section>
"""
    write(ROOT / "corrections" / "index.html", shell("Corrections | kunalai.in", "Corrections log for kunalai.in.", f"{SITE}/corrections/", body))


def redirects():
    pairs = [
        (ROOT / "what-the-ai" / "index.html", f"{SITE}/newsletter/", "/newsletter/", "What the AI!?"),
        (ROOT / "standards.html", f"{SITE}/standards/", "/standards/", "Standards"),
        (ROOT / "about.html", f"{SITE}/about/", "/about/", "About Kunal Mukherjee"),
        (ROOT / "conversations.html", f"{SITE}/conversations/", "/conversations/", "Conversations"),
    ]
    for path, canonical, target, title in pairs:
        write(path, redirect_page(canonical, target, title))
    # tools.html stays as the full directory. /tools/ is the modest hub.


def update_sitemap(stories):
    urls = [
        "/", "/work-money/", "/brands-business/", "/life-trust/", "/conversations/",
        "/newsletter/", "/tools/", "/learn/", "/about/", "/standards/", "/corrections/",
        "/tools.html", "/today/",
    ]
    urls += [story_url(s) for s in stories]
    for path in sorted((ROOT / "newsletter").glob("*.html")):
        if path.name != "index.html":
            urls.append(f"/newsletter/{path.name}")
    for path in sorted((ROOT / "stories").glob("*.html")):
        urls.append(f"/stories/{path.name}")
    today = dt.date.today().isoformat()
    body = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    # Keep existing sitemap entries that are still real files, so old indexed URLs stay listed.
    old = (ROOT / "sitemap.xml").read_text(encoding="utf-8") if (ROOT / "sitemap.xml").exists() else ""
    extra = []
    for loc in re.findall(r"<loc>(.*?)</loc>", old):
        path = loc.replace(SITE, "") or "/"
        if path not in urls:
            extra.append(loc)
    body += "".join(f"<url><loc>{E(u)}</loc><lastmod>{today}</lastmod></url>" for u in extra)
    write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


def update_feed(stories):
    items = []
    for story in stories[:30]:
        link = f"{SITE}{story_url(story)}"
        published = parse_when(story.get("published_at_ist"))
        pub = published.strftime("%a, %d %b %Y %H:%M:%S %z") if published else ""
        display = (
            f"{story.get('dek') or ''} "
            f"Published {nice_date(story.get('published_at_ist'))}. "
            f"Updated {nice_datetime(story.get('updated_at'))}."
        )
        items.append(
            f"<item><title>{E(story['headline'])}</title><link>{E(link)}</link>"
            f"<guid>{E(link)}</guid><pubDate>{E(pub)}</pubDate>"
            f"<description>{E(display.strip())}</description></item>"
        )
    write(ROOT / "stories.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
          f"<title>kunalai.in stories</title><link>{SITE}/</link>"
          "<description>AI is changing the world. Understand what it means for yours.</description>"
          f"{''.join(items)}</channel></rss>\n")


def update_llms(stories):
    lines = [
        "# kunalai.in",
        "",
        f"> {STRAP}",
        "",
        PROMISE,
        "",
        FUNCTIONAL,
        "",
        "## Who writes it",
        BIO,
        "22 years. Disney, UTV and Zoom TV. Emotix.",
        "",
        "## Key pages",
        f"- [Home]({SITE}/)",
        f"- [Work & Money]({SITE}/work-money/)",
        f"- [Brands & Business]({SITE}/brands-business/)",
        f"- [Life & Trust]({SITE}/life-trust/)",
        f"- [Newsletter]({SITE}/newsletter/)",
        f"- [Standards]({SITE}/standards/)",
        f"- [Corrections]({SITE}/corrections/)",
        f"- [About]({SITE}/about/)",
        "",
        "## Latest stories",
    ]
    for story in stories[:20]:
        lines.append(f"- [{story['headline']}]({SITE}{story_url(story)})")
    lines += ["", "Framework: The Human Line by Kunal Mukherjee.", "Newsletter: What the AI!? by Kunal Mukherjee.", ""]
    write(ROOT / "llms.txt", "\n".join(lines))


def saturday_from_stories(stories):
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
    if today.weekday() != 5 or not stories:
        return
    slug = f"week-of-{today.isoformat()}"
    path = ROOT / "newsletter" / f"{slug}.md"
    if path.exists():
        return
    week = [s for s in stories if str(s.get("published_at_ist") or "")[:10] >= (today - dt.timedelta(days=6)).isoformat()]
    chosen = week or stories[:6]
    lines = [
        "---",
        f"title: What the AI!? — week of {today.isoformat()}",
        f"date: {today.isoformat()}",
        "topic: Weekly",
        "summary: One important idea from the week's stories, with a human point of view.",
        "---",
        "",
        "**THINK.** What changed this week.",
        "",
        "**LEARN.** Why it matters for work, money, brands or daily life.",
        "",
        "**DO.** One proportionate action.",
        "",
    ]
    for story in chosen[:6]:
        lines += [
            f"## {story['headline']}",
            "",
            story.get("dek") or "",
            "",
            f"What you can do: {story.get('takeaway')}",
            "",
            f"[Read the story](https://kunalai.in/stories/{story['canonical_slug']}/)",
            "",
        ]
    path.write_text("\n".join(lines), encoding="utf-8")


def build_editorial():
    stories = published_stories()
    saturday_from_stories(stories)
    if not stories:
        raise SystemExit("no published stories")
    homepage(stories)
    beat_page(stories, "work-money", "Work & Money", "Jobs, income, savings, fraud and the skills worth building.")
    beat_page(stories, "brands-business", "Brands & Business", "Marketing, products, search, commerce and the trust those systems depend on.")
    beat_page(stories, "life-trust", "Life & Trust", "Family, privacy, safety, education and human capability.")
    for story in stories:
        story_page(story)
    conversations(stories)
    newsletter_archive()
    tools_page()
    about_page()
    standards_page()
    corrections_page()
    redirects()
    update_sitemap(stories)
    update_feed(stories)
    update_llms(stories)
    print(f"editorial build: {len(stories)} stories")


if __name__ == "__main__":
    build_editorial()
