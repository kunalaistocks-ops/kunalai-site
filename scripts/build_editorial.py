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
    all_corrections, card_fields, load_corrections, published_stories, story_url,
)

SITE = "https://kunalai.in"
E = html.escape
BIO = (
    "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. "
    "Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter "
    "What the AI!? on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee."
)
STRAP = "AI is changing the world. Understand what it means for yours."
BRIEF = "Understand the change. Decide what to do with it."
PROMISE = "AI is changing the world. We explain what matters, what it means for you, and what you can do about it."
FUNCTIONAL = "Independent, human-led AI journalism and practical ideas for people, brands and businesses. By Kunal Mukherjee, Mumbai."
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
            "description": BRIEF,
            "inLanguage": "en-IN",
            "publisher": {"@id": "https://kunalai.in/#kunal"},
            "author": {"@id": "https://kunalai.in/#kunal"},
        },
    ],
}
NAV = [
    ("Today in AI", "/today/", "today"),
    ("Work & money", "/work-money/", "work-money"),
    ("Brands & business", "/brands-business/", "brands-business"),
    ("Life & trust", "/life-trust/", "life-trust"),
    ("Tools", "/tools/", "tools"),
    ("The Human Line", "/human-line.html", "human-line"),
    ("About Kunal", "/about/", "about"),
]
BEAT_LABEL = {
    "work-money": "Work & money",
    "brands-business": "Brands & business",
    "life-trust": "Life & trust",
}
BEAT_DEK = {
    "work-money": "Your career, your skills, your income. How AI changes the work you do.",
    "brands-business": "How AI changes marketing, consumer behaviour, growth and the way companies compete.",
    "life-trust": "What AI means for your family, learning, creativity, privacy and everyday decisions.",
}
LENS_LABEL = {"opportunity": "Opportunity", "caution": "Risk & trust"}
TOOLS = [
    ("Brain Gym", "/brain-gym/", "Thinking", "Train your thinking, not just your prompting."),
    ("Work Wrapped", "/work-wrapped/", "Career", "Prepare for your next appraisal with a structured reflection."),
    ("Andaaz Se", "/family-cookbook/", "Family", "Preserve family recipes and the stories behind them."),
    ("Price of Laziness", "/learn/price-of-laziness/", "Money", "Understand the hidden cost of quick-commerce habits."),
    ("Learn by doing", "/learn/", "Learning", "Real tasks at work and home, plus a prompting course."),
    ("Prompt library", "/explore.html", "Prompts", "Find a starting prompt for everyday tasks."),
    ("The Human Line", "/human-line.html", "Decisions", "Decide what AI should take on and what stays with a person."),
    ("All free tools", "/built/", "Tools", "Explore the complete existing collection."),
]
HUMAN_TASKS = [
    ("Notes from an internal meeting", 0),
    ("First-pass competitor research", 2),
    ("Writing the campaign brief", 6),
    ("Writing performance reviews", 9),
]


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
<link rel="alternate" type="application/rss+xml" title="kunalai.in stories" href="/stories.xml">
<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml">
<link rel="author" href="https://kunalai.in/about/">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">
<link rel="stylesheet" href="/type.css">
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
<div class="strap"><div class="wrap"><p class="kicker">The AI Brief</p><p class="strap-line">AI is changing the world.</p><p class="strap-line strap-line-2">Understand what it means for yours.</p></div></div>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap footer-grid">
  <div>
    <a class="logo" href="/">kunalai<span>.in</span></a>
    <p>{E(FUNCTIONAL)}</p>
  </div>
  <div>
    <h2>Explore</h2>
    <a href="/today/">Latest edition</a>
    <a href="/newsletter/">What the AI!?</a>
    <a href="/tools/">Free tools and learning</a>
    <a href="/human-line.html">The Human Line by Kunal Mukherjee</a>
  </div>
  <div>
    <h2>Connect</h2>
    <a href="/about/">About Kunal</a>
    <a href="https://www.linkedin.com/in/kunal--mukherjee/" rel="noopener">LinkedIn</a>
    <a href="https://www.instagram.com/whattheai2027/" rel="noopener">Instagram</a>
    <a href="https://www.youtube.com/@whattheai2027" rel="noopener">YouTube</a>
    <a href="/standards/">Standards</a>
    <a href="/corrections/">Corrections</a>
    <a href="/privacy.html">Privacy</a>
  </div>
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
    newest_day = str(stories[0].get("published_at_ist") or "")[:10]
    current = [s for s in stories if str(s.get("published_at_ist") or "")[:10] == newest_day] or stories
    leads = [s for s in current if s.get("homepage_lead")]
    return (leads or current)[0]


def read_minutes(story):
    words = len(re.findall(r"\w+", str(story.get("_body") or "")))
    return max(1, round(words / 200) or 1)


def lens_tag(story):
    fields = card_fields(story)
    lens = fields["lens"]
    beat = BEAT_LABEL.get(story.get("beat"), story.get("beat") or "")
    return f'<span class="lens {E(lens)}">{E(LENS_LABEL.get(lens, lens))} · {E(beat)}</span>'


def same_day(left, right):
    return str(left or "")[:10] == str(right or "")[:10] and bool(str(left or "")[:10])


def story_meta(story):
    fields = card_fields(story)
    published = story.get("published_at_ist")
    refreshed = fields["refreshed_at"]
    meta = f'{time_html(published)} · {read_minutes(story)} min'
    if refreshed and not same_day(published, refreshed):
        meta += f' · Refreshed {time_html(refreshed)}'
    return meta


def card(story, show_thumb=True):
    fields = card_fields(story)
    beat = story.get("beat")
    lens = fields["lens"]
    return f"""<article class="card" data-beat="{E(beat)}" data-lens="{E(lens)}">
{lens_tag(story)}
<h3><a href="{story_url(story)}">{E(story['headline'])}</a></h3>
<p>{E(story.get('dek') or '')}</p>
<p class="means"><b>What it means:</b> {E(fields['what_it_means'])}</p>
<p class="meta">{story_meta(story)}</p>
<a class="go" href="{story_url(story)}">Read the analysis</a>
</article>"""


def newsletter_issues(limit=None):
    issues = []
    for path in sorted((ROOT / "newsletter").glob("*.md")):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        title, date, summary = path.stem, "", ""
        if text.startswith("---"):
            for line in text.split("---", 2)[1].splitlines():
                if line.startswith("title:"):
                    title = line.split(":", 1)[1].strip()
                elif line.startswith("date:"):
                    date = line.split(":", 1)[1].strip()
                elif line.startswith("summary:"):
                    summary = line.split(":", 1)[1].strip()
        issues.append({"title": title, "date": date, "summary": summary, "slug": path.stem})
    issues.sort(key=lambda i: i["date"], reverse=True)
    return issues[:limit] if limit else issues


def news_band():
    rows = []
    for issue in newsletter_issues(3):
        rows.append(
            f'<div class="issue"><small>{E(nice_date(issue["date"]))}</small>'
            f'<a href="/newsletter/{E(issue["slug"])}.html">{E(issue["title"])}</a>'
            f'<p>{E(issue["summary"])}</p></div>'
        )
    return f"""<section class="wrap section">
  <div class="news-band">
    <div>
      <p class="kicker">Every Saturday · Kunal Mukherjee</p>
      <h2>What the AI!?</h2>
      <p>One idea worth thinking about. What changed, why it matters, and what you can do about it.</p>
      <p class="band-actions"><a class="btn" href="/newsletter/#subscribe" data-newsletter>Explore the newsletter</a>
      <a class="btn secondary" href="https://vadersasaint.substack.com/" data-newsletter rel="noopener">Get it by email</a></p>
    </div>
    <div class="issue-list">{''.join(rows)}</div>
  </div>
</section>"""


def tool_cards(tools=None):
    items = tools or TOOLS
    return "".join(
        f'<a class="tool" href="{E(url)}" data-tool="{E((name + " " + group + " " + desc).lower())}">'
        f'<span class="lens">{E(group)}</span><h3>{E(name)}</h3><p>{E(desc)}</p>'
        f'<span class="go">Explore</span></a>'
        for name, url, group, desc in items
    )


def human_block():
    options = "".join(
        f'<option value="{score}"{" selected" if score == 6 else ""}>{E(name)}</option>'
        for name, score in HUMAN_TASKS
    )
    return f"""<section class="wrap section">
  <div class="human">
    <div>
      <p class="kicker">Framework</p>
      <h2>Draw the line.</h2>
      <p>AI can do the work. You still own the call. The Human Line by Kunal Mukherjee is a decision framework for automation, partnership and human responsibility.</p>
      <p><a class="go" href="/human-line.html">Open the framework</a></p>
    </div>
    <div>
      <label for="task">Where should AI stop and you start?</label>
      <select id="task">{options}</select>
      <div class="scale" aria-hidden="true"><span>0–3 · Hand it off</span><span>4–6 · Team up</span><span>7–10 · Hold it yourself</span></div>
      <p class="result" id="taskResult"></p>
      <p class="meta">Scores come from the published framework. Spend, hiring, pricing, legal and public statements always need a named person.</p>
    </div>
  </div>
</section>"""


def lens_filters(label):
    return f"""<div class="chips" role="group" aria-label="{E(label)}">
    <button type="button" data-filter="lens" data-value="all" aria-pressed="true">All perspectives</button>
    <button type="button" data-filter="lens" data-value="opportunity" aria-pressed="false">Opportunity</button>
    <button type="button" data-filter="lens" data-value="caution" aria-pressed="false">Risk &amp; trust</button>
  </div>"""


def homepage(stories):
    lead = pick_lead(stories)
    rest = [s for s in stories if s["id"] != lead["id"]]
    stack = rest[:3]
    sides = rest[3:6] or rest[:3]
    fields = card_fields(lead)
    proof_stat = lead.get("proof_stat") or ""
    proof_label = lead.get("proof_label") or "What it means"
    proof_note = lead.get("proof_note") or fields["what_it_means"]
    today = dt.datetime.now(IST).date()
    topics = "".join(
        f'<a class="topic" href="/{beat}/" data-beat-link><h3>{E(BEAT_LABEL[beat])}</h3>'
        f'<p>{E(BEAT_DEK[beat])}</p><strong>Explore {E(BEAT_LABEL[beat].lower())}</strong></a>'
        for beat in ("work-money", "brands-business", "life-trust")
    )
    stack_html = "".join(
        f'<a class="stack-story" href="{story_url(story)}">{lens_tag(story)}'
        f'<h3>{E(story["headline"])}</h3><span class="meta">{story_meta(story)}</span></a>'
        for story in stack
    )
    proof = ""
    if proof_stat:
        proof = f"""<aside class="proof" aria-label="Proof point">
    <div class="label">{E(proof_label)}</div>
    <div class="stat">{E(proof_stat)}</div>
    <small>{E(proof_note)}</small>
  </aside>"""
    body = f"""
<section class="wrap lead" aria-labelledby="lead-h">
  <div class="lead-copy">
    <p class="kicker">Today in AI</p>
    <p class="meta">{nice_date(today.isoformat())} · Daily edition</p>
    {lens_tag(lead)}
    <h1 id="lead-h"><a href="{story_url(lead)}" data-lead>{E(lead['headline'])}</a></h1>
    <p class="lead-dek">{E(lead['dek'])}</p>
    <div class="takeaway"><b>What it means:</b> {E(fields['what_it_means'])}</div>
    <p class="meta">{story_meta(lead)}</p>
    <p><a class="btn" href="{story_url(lead)}" data-lead>Read the analysis</a></p>
  </div>
  {proof}
  <div class="story-stack">{stack_html}</div>
</section>
<section class="wrap section">
  <div class="section-head"><h2>What matters to you?</h2></div>
  <div class="topic-grid">{topics}</div>
</section>
<section class="wrap section" data-filter-root>
  <div class="section-head"><h2>Two sides of the AI story</h2><a href="/today/" data-beat-link>All stories</a></div>
  {lens_filters("Filter stories by lens")}
  <div class="cards">{''.join(card(s) for s in sides)}</div>
</section>
{news_band()}
<section class="wrap section">
  <div class="section-head"><h2>Don’t just read about AI. Use it.</h2><a href="/tools/">All free tools</a></div>
  <div class="toolgrid">{tool_cards(TOOLS[:4])}</div>
  <p class="band-actions"><a class="btn secondary" href="/learn/">Learn by doing</a><a class="btn secondary" href="/explore.html">Find a prompt</a></p>
</section>
{human_block()}
<section class="wrap section about-mini">
  <div>
    <p class="kicker">About the author</p>
    <h2>Media, business and a human point of view.</h2>
    <p>{E(BIO)}</p>
    <p>He has 22 years across media, technology, AI, and startup ecosystems.</p>
    <p><a class="go" href="/about/">More about Kunal</a></p>
  </div>
  <div class="brandline"><span>TAM Media Research</span><span>Zoom TV</span><span>UTV</span><span>Disney</span><span>GIFT City</span><span>Emotix</span></div>
</section>
"""
    write(ROOT / "index.html", shell(
        "The AI Brief | kunalai.in",
        BRIEF,
        f"{SITE}/",
        body,
        current="home",
    ))


def today_page(stories):
    body = f"""
<section class="wrap beat-hero">
  <p class="kicker">The AI Brief</p>
  <h1>Today in AI</h1>
  <p class="dek">The developments that matter, with what happened, why it matters, and what you can do.</p>
</section>
<section class="wrap section" data-filter-root>
  {lens_filters("Filter today’s stories by lens")}
  <div class="cards">{''.join(card(s) for s in stories)}</div>
</section>
{news_band()}
"""
    write(ROOT / "today" / "index.html", shell(
        "Today in AI | kunalai.in",
        "Today in AI: the developments that matter, with a human interpretation and a practical next step.",
        f"{SITE}/today/",
        body,
        current="today",
    ))


def beat_page(stories, beat, title, dek):
    items = [s for s in stories if s.get("beat") == beat]
    evergreen = [s for s in items if s.get("evergreen")]
    latest = items[0] if items else None
    latest_html = card(latest) if latest else "<p>Stories will appear here as they are published.</p>"
    body = f"""
<section class="wrap beat-hero">
  <p class="kicker">Explore AI</p>
  <h1>{E(title)}</h1>
  <p class="dek">{E(dek)}</p>
</section>
<section class="wrap section">
  <div class="section-head"><h2>Latest story</h2></div>
  <div class="cards cards-one">{latest_html}</div>
</section>
<section class="wrap section" data-filter-root>
  {lens_filters("Filter by lens")}
  <div class="cards">{''.join(card(s) for s in items if not latest or s["id"] != latest["id"])}</div>
</section>
<section class="wrap section">
  <h2>Evergreen guides</h2>
  <div class="cards">{''.join(card(s, False) for s in evergreen) or '<p>Guides will appear here as they are published.</p>'}</div>
</section>
{news_band()}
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
    fields = card_fields(story)
    body = f"""
<article class="wrap article">
  <p class="kicker">{E(BEAT_LABEL.get(story.get('beat'), ''))}</p>
  <div class="measure">
    {lens_tag(story)}
    <h1>{E(story['headline'])}</h1>
    <p class="dek">{E(story['dek'])}</p>
    <p class="meta">{story_meta(story)} · Kunal Mukherjee · Evidence grade {E(grade)}</p>
    <p class="meta">{E(grade_note)}</p>
    <div class="takeaway"><b>What this means for you</b><p>{E(fields['what_it_means'])}</p></div>
    <h2>What happened</h2>
    <p>{E(fields['fact'])}</p>
    <h2>Why it matters</h2>
    <p>{E(fields['why'])}</p>
    <h2>What you can do</h2>
    <p>{E(fields['action'])}</p>
    {md_to_html(story.get('_body') or '')}
    <h2>Evidence grade</h2>
    <p>Grade {E(grade)}. {E(grade_note)}</p>
    <h2>Sources</h2>
    <ol class="evidence">{sources}</ol>
    <h2 id="corrections">Corrections</h2>
    {corr_html}
    <p class="meta">Seen a mistake? Write to <a href="mailto:kunalai.in@gmail.com?subject=Correction">kunalai.in@gmail.com</a>. Every fix is listed on <a href="/corrections/">Corrections</a>.</p>
    <p class="band-actions"><a class="btn" href="/newsletter/#subscribe" data-newsletter>Get the Saturday newsletter</a>
    <a class="btn secondary" href="/{E(story.get('beat'))}/">More {E(BEAT_LABEL.get(story.get('beat'), ''))}</a></p>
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
                    title = line.split(":", 1)[1].strip().strip('"')
                if line.startswith("date:"):
                    date = line.split(":", 1)[1].strip()
                if line.startswith("summary:"):
                    summary = line.split(":", 1)[1].strip().strip('"')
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
    body = f"""
<section class="wrap beat-hero">
  <p class="kicker">Practical AI</p>
  <h1>Tools and learning</h1>
  <p class="dek">Free resources for work and daily life. Search, or pick a task.</p>
</section>
<section class="wrap section">
  <div class="searchbar"><label class="skip" for="toolSearch">Find a tool</label><input id="toolSearch" type="search" placeholder="Find a tool, task or prompt" aria-label="Find a tool"></div>
  <div class="toolgrid" id="toolList">{tool_cards()}</div>
</section>
{human_block()}
"""
    write(ROOT / "tools" / "index.html", shell(
        "Tools and learning | kunalai.in",
        "Free tools and learning from kunalai.in, including Brain Gym, Work Wrapped and the prompt library.",
        f"{SITE}/tools/",
        body,
        current="tools",
    ))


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
    write(ROOT / "about" / "index.html", shell("About Kunal Mukherjee | kunalai.in", BIO, f"{SITE}/about/", body, current="about"))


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
        "/tools.html", "/today/", "/human-line.html", "/brain-gym/", "/built/",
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
            f"What it means: {card_fields(story)['what_it_means']} "
            f"Published {nice_date(story.get('published_at_ist'))}."
            + (
                f" Refreshed {nice_date(card_fields(story)['refreshed_at'])}."
                if not same_day(story.get("published_at_ist"), card_fields(story)["refreshed_at"])
                else ""
            )
        )
        items.append(
            f"<item><title>{E(story['headline'])}</title><link>{E(link)}</link>"
            f"<guid>{E(link)}</guid><pubDate>{E(pub)}</pubDate>"
            f"<description>{E(display.strip())}</description></item>"
        )
    write(ROOT / "stories.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
          f"<title>kunalai.in stories</title><link>{SITE}/</link>"
          f"<description>{E(BRIEF)}</description>"
          f"{''.join(items)}</channel></rss>\n")


def update_llms(stories):
    lines = [
        "# kunalai.in",
        "",
        f"> {BRIEF}",
        "",
        STRAP,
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
        f"- [Today in AI]({SITE}/today/)",
        f"- [Work and money]({SITE}/work-money/)",
        f"- [Brands and business]({SITE}/brands-business/)",
        f"- [Life and trust]({SITE}/life-trust/)",
        f"- [Tools and learning]({SITE}/tools/)",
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
    today_page(stories)
    beat_page(stories, "work-money", "Work & money", BEAT_DEK["work-money"])
    beat_page(stories, "brands-business", "Brands & business", BEAT_DEK["brands-business"])
    beat_page(stories, "life-trust", "Life & trust", BEAT_DEK["life-trust"])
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
