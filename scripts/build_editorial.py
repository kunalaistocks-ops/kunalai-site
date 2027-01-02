#!/usr/bin/env python3
"""Generate the editorial pages in Kunal's redesign layout, from published stories."""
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
import media  # noqa: E402
from story_images import attach_story_images  # noqa: E402

SITE = "https://kunalai.in"
E = html.escape
BIO = (
    "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. "
    "Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter "
    "What the AI!? on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee."
)
BRIEF = "Understand the change. Decide what to do with it."
PROMISE = "What AI means for your job, your business and your life. Without the jargon. Beyond the hype."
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
]
BEAT_LABEL = {
    "work-money": "Work",
    "brands-business": "Business",
    "life-trust": "Life & trust",
}
BEAT_TITLE = {
    "work-money": "Work & money",
    "brands-business": "Brands & business",
    "life-trust": "Life & trust",
}
BEAT_DEK = {
    "work-money": "Your career, your skills, your income. How AI changes the work you do.",
    "brands-business": "How AI changes marketing, consumer behaviour, growth and the way companies compete.",
    "life-trust": "What AI means for your family, learning, creativity, privacy and everyday decisions.",
}
COVER_WORD = {"work-money": "WORK", "brands-business": "BRAND", "life-trust": "LIFE"}
LENS_LABEL = {"opportunity": "Opportunity", "caution": "Risk & trust"}
TOOLS = [
    ("Brain Gym", "↻", "/brain-gym/", "Thinking", "Train your thinking, not just your prompting."),
    ("Work Wrapped", "✓", "/work-wrapped/", "Career", "Prepare for your next appraisal with a structured reflection."),
    ("Andaaz Se", "♡", "/family-cookbook/", "Family", "Preserve family recipes and the stories behind them."),
    ("Price of Laziness", "₹", "/learn/price-of-laziness/", "Money", "Understand the hidden cost of quick-commerce habits."),
    ("Learn by doing", "→", "/learn/", "Learning", "Real tasks at work and home, plus a prompting course."),
    ("Prompt library", "✳", "/explore.html", "Prompts", "Find a starting prompt for everyday tasks."),
    ("The Human Line", "Ⅱ", "/human-line/", "Decisions", "Decide what AI should take on and what stays with a person."),
    ("All free tools", "+", "/built/", "Tools", "Explore the complete existing collection."),
]
SEARCH_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg>'
)
MENU_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 6h18M3 12h18M3 18h18"/></svg>'
)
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


def short_date(value):
    when = parse_when(value)
    if not when:
        return E(str(value or ""))
    return f"{when.day} {when.strftime('%b %Y')}"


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


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


ARROW = '<span class="arrow" aria-hidden="true">→</span>'


def with_arrow(text):
    return f"{E(text)} {ARROW}"


def shell(title, description, canonical, body, current="", extra_ld=None, og_type="website", extra_script=""):
    from editorial_chrome import document

    if extra_ld and "@graph" not in extra_ld:
        ld = {"@context": "https://schema.org", "@graph": PERSON_LD["@graph"] + [extra_ld]}
    else:
        ld = extra_ld or PERSON_LD
    return document(
        title,
        description,
        canonical,
        body,
        current=current,
        extra_script=extra_script,
        og_type=og_type,
        json_ld=json.dumps(ld, ensure_ascii=False),
    )


def pick_lead(stories):
    newest_day = str(stories[0].get("published_at_ist") or "")[:10]
    current = [s for s in stories if str(s.get("published_at_ist") or "")[:10] == newest_day] or stories
    leads = [s for s in current if s.get("homepage_lead")]
    return (leads or current)[0]


def read_minutes(story):
    words = len(re.findall(r"\w+", str(story.get("_body") or "")))
    return max(1, round(words / 200) or 1)


def lens_of(story):
    return card_fields(story)["lens"]


INDIA_MARK = re.compile(
    r"\b(india|indian|rbi|dicgc|sbi|meity|indiaai|mahindra|mumbai|delhi|"
    r"bengaluru|bangalore|chennai|kolkata|hyderabad|pune|gift city)\b",
    re.I,
)
SECURITY_MARK = re.compile(
    r"\b(cyber|security|privacy|scam|scams|fraud|cryptograph\w*|cryptanalysis|"
    r"encryption|vulnerabilit\w*|unauthori[sz]ed|defen[cs]e|safeguard\w*|"
    r"breach|phishing|personal data|account data)\b",
    re.I,
)
TRUST_MARK = re.compile(r"\b(trust|trusted|trusts)\b", re.I)
SKILL_MARK = re.compile(
    r"\b(skill|skills|leadership|training|academy|managers?|management)\b",
    re.I,
)
QUESTION_MARK = re.compile(
    r"\?|\b(question|questions|asks whether|accountability|regulat\w*|hiring|"
    r"ethic\w*|governance|liability|disclos\w*)\b",
    re.I,
)
LEARN_MARK = re.compile(
    r"\b(math|maths|mathematics|learning|education|science|reasoning|ai index)\b",
    re.I,
)


def story_text(story):
    parts = [
        story.get("headline"),
        story.get("dek"),
        story.get("subject"),
        story.get("geography"),
        story.get("subbeat"),
    ]
    return " ".join(str(part) for part in parts if part)


def india_story(story, text):
    geography = str(story.get("geography") or "")
    return bool(re.search(r"\bindia\b", geography, re.I) or INDIA_MARK.search(text))


def story_mark(story):
    """Pick a tile glyph from the story's meaning. IN is reserved for India."""
    text = story_text(story)
    if SECURITY_MARK.search(text):
        return ("!", "dark")
    if india_story(story, text):
        return ("IN", "green")
    if TRUST_MARK.search(text):
        return ("!", "dark")
    if SKILL_MARK.search(text):
        return ("A+", "green")
    if LEARN_MARK.search(str(story.get("headline") or "") + " " + str(story.get("subject") or "")):
        return ("∑", "green")
    if QUESTION_MARK.search(text):
        return ("?", "")
    return ("↗", "green")


def tag(story):
    lens = lens_of(story)
    kind = BEAT_LABEL.get(story.get("beat"), "")
    worry = " worry" if lens != "opportunity" else ""
    return f'<span class="tag{worry}">{E(LENS_LABEL.get(lens, lens))} · {E(kind)}</span>'


def photo_of(story):
    photo = media.first_photo(story)
    return photo if photo and photo.get("files") else None


def card_photo(story, eager=False):
    photo = photo_of(story)
    if not photo:
        return ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    files = photo["files"]
    big = files[-1]
    srcset = ", ".join(f"{path} {width}w" for width, height, path in files)
    credit = media.credit(photo)
    return (
        f'<a class="card-photo" href="{story_url(story)}" tabindex="-1" aria-hidden="true">'
        f'<img src="{files[0][2]}" srcset="{srcset}" sizes="(min-width:1000px) 370px, (min-width:680px) 46vw, 100vw" '
        f'width="{big[0]}" height="{big[1]}" alt="{E(story["headline"])}" {load}></a>'
        f'<p class="card-credit">{credit}</p>'
    )


def article(story, eager=False):
    fields = card_fields(story)
    lens = "risk" if lens_of(story) != "opportunity" else "opportunity"
    photo = card_photo(story, eager)
    return (
        f'<article class="card{" has-photo" if photo else ""}" data-lens="{lens}">{photo}'
        f'<div class="card-copy">{tag(story)}'
        f'<a href="{story_url(story)}"><h3>{E(story["headline"])}</h3></a>'
        f'<p>{E(story.get("dek") or "")}</p>'
        f'<p><b>What it means:</b> {E(fields["what_it_means"])}</p>'
        f'<div class="meta">{short_date(story.get("published_at_ist"))} · {read_minutes(story)} min</div>'
        f'<a href="{story_url(story)}" class="go">Read the analysis {ARROW}</a></div></article>'
    )


def heading(title, link="", text=""):
    extra = f'<a class="link" href="{link}">{with_arrow(text)}</a>' if link else ""
    return f'<div class="heading"><h2>{E(title)}</h2>{extra}</div>'


def pagehead(label, title, desc):
    return f'<div class="pagehead"><div class="eyebrow">{E(label)}</div><h1>{E(title)}</h1><p>{E(desc)}</p></div>'


def tool_cards(tools=None, title_tag="h3"):
    items = tools or TOOLS
    return "".join(
        f'<a class="tool" href="{E(url)}"><span class="tool-icon">{icon}</span>'
        f'<span class="tag">{E(group)}</span><{title_tag}>{E(name)}</{title_tag}><p>{E(desc)}</p>'
        f'<span class="link">Explore →</span></a>'
        for name, icon, url, group, desc in items
    )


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
    issues.sort(key=lambda item: item["date"], reverse=True)
    return issues[:limit] if limit else issues


def news_band():
    rows = []
    for issue in newsletter_issues(3):
        rows.append(
            f'<div class="issue"><small>{short_date(issue["date"])}</small>'
            f'<a href="/newsletter/{E(issue["slug"])}.html">{E(issue["title"])} →</a></div>'
        )
    return (
        '<div class="news-band"><div><div class="eyebrow">Every Saturday · By Kunal Mukherjee</div>'
        "<h2>WHAT<br>THE AI!?</h2>"
        "<p>One idea worth thinking about. What changed, why it matters, and what you can do about it.</p>"
        '<div style="display:flex;gap:9px;flex-wrap:wrap;margin-top:19px">'
        '<a class="cta" href="/newsletter/">Explore the newsletter</a>'
        '<a class="secondary" href="https://vadersasaint.substack.com/" target="_blank" rel="noopener">Get it by email</a>'
        f'</div></div><div class="issue-list">{"".join(rows)}</div></div>'
    )


def human_block():
    return """<div class="human"><div><div class="eyebrow">The Human Line</div><h2>Draw the line.</h2><p>AI can do the work. You still own the call. A simple framework for decisions about automation, partnership and human responsibility.</p><a href="/human-line/" class="link" style="display:inline-block;margin-top:15px">Explore the framework →</a></div><div><label for="task">Where should AI stop and you start?</label><select id="task"><option value="0">Summarise internal meeting notes</option><option value="2">First-pass competitor research</option><option value="6" selected>Write a campaign brief</option><option value="9">Write a performance review</option></select><div class="scale"><div>0–3 · Hand off</div><div>4–6 · Team up</div><div>7–10 · Hold</div></div><div id="taskResult" class="result"></div><p class="sub" style="margin-top:6px">Illustrative task scores from the existing framework.</p></div></div>"""


def filter_controls():
    return (
        '<div class="filterrow" role="group" aria-label="Filter stories">'
        '<button class="filter active" data-filter="all" type="button">All perspectives</button>'
        '<button class="filter" data-filter="opportunity" type="button">Opportunity</button>'
        '<button class="filter" data-filter="risk" type="button">Risk &amp; trust</button></div>'
    )


def mount_list(stories):
    cards = "".join(article(story, eager=index == 0) for index, story in enumerate(stories))
    return filter_controls() + '<div id="storyList" class="grid">' + cards + "</div>"


def homepage(stories):
    lead = pick_lead(stories)
    rest = [s for s in stories if s["id"] != lead["id"]]
    stack = rest[:3]
    sides = rest[3:6] or rest[:3]
    cover = COVER_WORD.get(lead.get("beat"), "WORK")
    stack_html = []
    for story in stack:
        icon, tone = story_mark(story)
        tone_class = f" {tone}" if tone else ""
        photo = photo_of(story)
        if photo:
            files = photo["files"]
            thumb = (
                f'<span class="miniart miniart-photo"><img src="{files[0][2]}" srcset="{files[-1][2]} {files[-1][0]}w" '
                f'width="{files[-1][0]}" height="{files[-1][1]}" alt="" loading="lazy" decoding="async"></span>'
            )
        else:
            thumb = f'<div class="miniart{tone_class}">{icon}</div>'
        stack_html.append(
            f'<a class="stack-story" href="{story_url(story)}"><div>{tag(story)}'
            f'<h3>{E(story["headline"])}</h3><div class="meta">{read_minutes(story)} min · Analysis</div></div>'
            f'{thumb}</a>'
        )
    topics = []
    marks = ["↗", "◎", "♡"]
    for index, beat in enumerate(("work-money", "brands-business", "life-trust")):
        topics.append(
            f'<a class="topic" href="/{beat}/"><span class="num">{marks[index]}</span>'
            f'<h3>{E(BEAT_TITLE[beat])}</h3><p>{E(BEAT_DEK[beat])}</p>'
            f'<strong>Explore {E(BEAT_TITLE[beat].lower())} →</strong></a>'
        )
    lead_photo = photo_of(lead)
    if lead_photo:
        files = lead_photo["files"]
        big = files[-1]
        srcset = ", ".join(f"{path} {width}w" for width, height, path in files)
        hero = (
            f'<a class="art art-hero art-photo" href="{story_url(lead)}" tabindex="-1" aria-hidden="true">'
            f'<img src="{files[0][2]}" srcset="{srcset}" sizes="(min-width:900px) 520px, 100vw" '
            f'width="{big[0]}" height="{big[1]}" alt="{E(lead["headline"])}" fetchpriority="high"></a>'
        )
        lead_credit = f'<p class="card-credit">{media.credit(lead_photo)}</p>'
    else:
        hero = f'<div class="art art-hero"><small>THE HUMAN QUESTION</small><div class="big">{cover}</div><div class="line"></div><div class="big" style="color:#f4aa8c">AI</div><small>WHAT CHANGES NEXT?</small></div>'
        lead_credit = ""
    body = f"""<section class="masthead"><div><div class="eyebrow">AI. Through a human lens.</div><h1>AI is changing the world.<br><em>Understand yours.</em></h1></div><div><p>{E(PROMISE)}</p><div class="byline">By <a href="/about/"><b>Kunal Mukherjee</b></a> · Human + AI</div></div></section>
<section class="section">{heading("The AI briefing", "/today/", "Read the edition")}<div class="feature"><article class="feature-main">{hero}<div class="feature-body">{tag(lead)}<a href="{story_url(lead)}"><h2>{E(lead["headline"])}</h2></a><p class="desc">{E(lead.get("dek") or "")}</p><div class="meta">{short_date(lead.get("published_at_ist"))} · {read_minutes(lead)} min</div>{lead_credit}<a href="{story_url(lead)}" class="link">What it means for you {ARROW}</a></div></article><div class="story-stack">{''.join(stack_html)}</div></div></section>
<section class="section">{heading("What matters to you?")}<div class="topic-grid">{''.join(topics)}</div></section>
<section class="section">{heading("Two sides of the AI story", "/today/", "All stories")}{mount_list(sides)}</section>
<section class="section">{news_band()}</section>
<section class="section">{heading("Don’t just read about AI. Use it.", "/tools/", "All free tools")}<div class="toolgrid">{tool_cards(TOOLS[:4])}</div><div style="margin-top:16px;display:flex;gap:10px;flex-wrap:wrap"><a class="secondary" href="/learn/">Learn by doing</a><a class="secondary" href="/explore.html">Find a prompt</a></div></section>
<section class="section">{human_block()}</section>
<section class="section about-mini"><div><div class="eyebrow">About the author</div><h2>Media, business and a human point of view.</h2><p class="desc">Kunal Mukherjee has spent 22 years building brands and businesses. Now he explores how AI changes the world for people who don't have time to become technologists.</p><a class="link" href="/about/" style="display:inline-block;margin-top:12px">More about Kunal →</a></div><div class="brandline"><span>TAM Media Research</span><span>Zoom TV</span><span>UTV</span><span>Disney</span><span>GIFT City</span><span>MICA</span></div></section>"""
    write(ROOT / "index.html", shell("kunalai.in | The AI Brief", BRIEF, f"{SITE}/", body, current="home"))


def today_page(stories):
    body = (
        pagehead("The daily edition", "Today in AI", "The developments that matter, with a human interpretation.")
        + '<section class="section">' + heading("All stories") + mount_list(stories) + "</section>"
        + '<section class="section">' + news_band() + "</section>"
    )
    write(ROOT / "today" / "index.html", shell(
        "Today in AI | kunalai.in",
        "Today in AI: the developments that matter, with a human interpretation.",
        f"{SITE}/today/",
        body,
        current="today",
    ))


def beat_page(stories, beat):
    items = [s for s in stories if s.get("beat") == beat]
    body = (
        pagehead("Explore AI", BEAT_TITLE[beat], BEAT_DEK[beat])
        + '<section class="section">' + heading("Stories") + mount_list(items) + "</section>"
        + '<section class="section">' + news_band() + "</section>"
    )
    write(ROOT / beat / "index.html", shell(
        f"{BEAT_TITLE[beat]} | kunalai.in",
        BEAT_DEK[beat],
        f"{SITE}/{beat}/",
        body,
        current=beat,
    ))


def story_page(story, stories):
    fields = card_fields(story)
    lens = lens_of(story)
    kind = BEAT_LABEL.get(story.get("beat"), "")
    label = f"{kind} · {LENS_LABEL.get(lens, lens)}"
    sources = "".join(
        f'<li><a href="{E(url)}" rel="noopener">{E(url)}</a></li>'
        for url in story.get("original_source_urls") or []
    )
    related = [s for s in stories if s["id"] != story["id"]][:2]
    beat = story.get("beat") or "life-trust"
    picture = media.big_photo(story)
    body = pagehead(label, story["headline"], story.get("dek") or "") + f"""<div class="reading"><div class="meta">Kunal Mukherjee · {short_date(story.get("published_at_ist"))} · {read_minutes(story)} min</div>{picture}<div class="callout"><b>What this means for you</b><p>{E(fields["what_it_means"])}</p></div><h2>What happened</h2><p>{E(fields["fact"])}</p><h2>Why it matters</h2><p>{E(fields["why"])}</p><h2>What you can do</h2><p>{E(fields["action"])}</p>{md_to_html(story.get("_body") or "")}<h2>Sources</h2><ol>{sources}</ol><p><a class="link" href="/today/">View original edition and sources ↗</a></p><div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:24px"><a class="cta" href="/newsletter/">Get the Saturday newsletter</a><a class="secondary" href="/{E(beat)}/">More {E(BEAT_TITLE.get(beat, ""))}</a></div><h2>Read next</h2><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">{''.join(article(s) for s in related)}</div></div>"""
    ld = {
        "@type": "NewsArticle",
        "headline": story["headline"],
        "description": story.get("seo_description") or story.get("dek"),
        "datePublished": story.get("published_at_ist"),
        "dateModified": story.get("updated_at"),
        "author": {"@id": "https://kunalai.in/#kunal"},
        "publisher": {"@id": "https://kunalai.in/#kunal"},
        "mainEntityOfPage": f"{SITE}{story_url(story)}",
        "image": story.get("og_image") or f"{SITE}/og-image.png",
    }
    write(ROOT / "stories" / story["canonical_slug"] / "index.html", shell(
        story.get("seo_title") or story["headline"],
        story.get("seo_description") or story.get("dek") or "",
        f"{SITE}{story_url(story)}",
        body,
        extra_ld=ld,
        og_type="article",
    ))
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
    cards = []
    for story in items:
        cards.append(
            f'<article class="card"><span class="tag">{E(story.get("attribution") or "Attributed claim")}</span>'
            f'<h3>“{E(story["quote_exact"])}”</h3>'
            f'<p>{E(story.get("why_it_matters") or "")}</p>'
            f'<a class="go" href="{story_url(story)}">Context →</a></article>'
        )
    body = pagehead("Conversations", "Conversations", "Important things people and institutions said, with the original source, date and context.")
    body += '<section class="section">' + heading("Attributed claims") + '<div class="grid">' + ("".join(cards) or "<p>No attributed claims are published yet.</p>") + "</div></section>"
    write(ROOT / "conversations" / "index.html", shell(
        "Conversations | kunalai.in",
        "Attributed claims with original sources, dates and context.",
        f"{SITE}/conversations/",
        body,
    ))


def newsletter_archive():
    cards = []
    for issue in newsletter_issues():
        cards.append(
            f'<article class="card"><span class="tag">{short_date(issue["date"])}</span>'
            f'<h3>{E(issue["title"])}</h3><p>{E(issue["summary"])}</p>'
            f'<a class="go" href="/newsletter/{E(issue["slug"])}.html">Find this issue ↗</a></article>'
        )
    body = pagehead("Every Saturday", "WHAT THE AI!?", "One important idea. A human point of view. Practical ways to act on what changed.")
    body += """<section class="section"><div style="display:flex;gap:10px;flex-wrap:wrap"><a class="cta" href="https://vadersasaint.substack.com/" target="_blank" rel="noopener">Subscribe by email ↗</a><a class="secondary" href="/newsletter/">Choose LinkedIn or email ↗</a></div></section>"""
    body += f'<section class="section">{heading("From the archive", "/newsletter/", "Full archive")}<div class="grid">{"".join(cards)}</div></section>'
    write(ROOT / "newsletter" / "index.html", shell(
        "What the AI!? by Kunal Mukherjee",
        "Saturday editions of What the AI!? by Kunal Mukherjee.",
        f"{SITE}/newsletter/",
        body,
        current="newsletter",
    ))


def tools_page():
    body = pagehead("Practical AI", "Tools & learning", "Free, useful resources to help you do better at work and in life. Search or pick a task.")
    body += f'<section class="section"><div class="searchbar"><input id="toolSearch" placeholder="Find a tool, task or prompt…" aria-label="Find a tool"></div><div class="toolgrid" id="toolList">{tool_cards(title_tag="h2")}</div></section>'
    body += f'<section class="section">{human_block()}</section>'
    write(ROOT / "tools" / "index.html", shell(
        "Tools & learning | kunalai.in",
        "Free tools and learning from kunalai.in.",
        f"{SITE}/tools/",
        body,
        current="tools",
    ))


HUMAN_LINE_BODY = """<div class="pagehead"><div class="eyebrow">Kunal Mukherjee’s framework</div><h1>The Human Line by Kunal Mukherjee</h1><p>A decision framework for when to hand a task to AI, work together, or retain human control.</p></div>
<section class="section"><div class="eyebrow">The Human Line</div><h2>Draw the line.</h2><p>AI can do the work. You still own the call. A simple framework for decisions about automation, partnership and human responsibility.</p><p>Where should AI stop and you start?</p><p><a href="/human-line.html">Open the full framework</a></p></section>
<form class="hl" id="hl"><div><h2>Score a task</h2><p><label for="task">The task (optional)</label></p><input class="in" type="text" id="task" autocomplete="off"><p><button type="button" class="secondary" data-ex="Writing the campaign brief|1|1|1|2|1">Fill in an example</button></p><fieldset><legend>Reversibility</legend><p>Can it be undone if it’s wrong?</p><div class="o3"><label><input type="radio" name="f0" value="0"><span>Easily</span></label><label><input type="radio" name="f0" value="1"><span>With some cost</span></label><label><input type="radio" name="f0" value="2"><span>Never</span></label></div></fieldset><fieldset><legend>Verification</legend><p>Can you check it quickly?</p><div class="o3"><label><input type="radio" name="f1" value="0"><span>In minutes</span></label><label><input type="radio" name="f1" value="1"><span>With effort</span></label><label><input type="radio" name="f1" value="2"><span>Hardly at all</span></label></div></fieldset><fieldset><legend>Confidentiality</legend><p>Is it sensitive?</p><div class="o3"><label><input type="radio" name="f2" value="0"><span>Public</span></label><label><input type="radio" name="f2" value="1"><span>Internal</span></label><label><input type="radio" name="f2" value="2"><span>Personal or client data</span></label></div></fieldset><fieldset><legend>Judgment</legend><p>Does it need taste?</p><div class="o3"><label><input type="radio" name="f3" value="0"><span>Follows rules</span></label><label><input type="radio" name="f3" value="1"><span>Some judgment</span></label><label><input type="radio" name="f3" value="2"><span>Brand or strategy</span></label></div></fieldset><fieldset><legend>Relationships</legend><p>Who is affected if it’s wrong?</p><div class="o3"><label><input type="radio" name="f4" value="0"><span>Nobody</span></label><label><input type="radio" name="f4" value="1"><span>Your team</span></label><label><input type="radio" name="f4" value="2"><span>A client, employee or your name</span></label></div></fieldset></div>
<div class="ev rs" aria-live="polite"><p id="tot"></p><p id="zone"></p><p id="say"></p><div class="scale" aria-hidden="true"><div>0–3 · Hand off</div><div>4–6 · Team up</div><div>7–10 · Hold</div></div><p>One rule above the score: spend, hiring, pricing, legal and public statements always need a named person, whatever the score.</p></div></form>
<section class="section"><h2>Eight common tasks, scored</h2><table class="hlt"><thead><tr><th scope="col">Task</th><th scope="col">Score</th><th scope="col">Decision</th></tr></thead><tbody><tr><th scope="row">Notes from an internal meeting</th><td>0</td><td>Hand it off</td></tr><tr><th scope="row">Resizing and reformatting campaign assets</th><td>1</td><td>Hand it off</td></tr><tr><th scope="row">First-pass competitor research</th><td>2</td><td>Hand it off</td></tr><tr><th scope="row">Notes from a board or leadership meeting</th><td>4</td><td>Team up</td></tr><tr><th scope="row">A campaign concept for a launch</th><td>6</td><td>Team up</td></tr><tr><th scope="row">Writing the campaign brief</th><td>6</td><td>Team up</td></tr><tr><th scope="row">Replying to an upset key client</th><td>7</td><td>Hold it yourself</td></tr><tr><th scope="row">Writing performance reviews</th><td>9</td><td>Hold it yourself</td></tr></tbody></table></section>
<section class="section"><h2>Use it with a team</h2><p><a class="cta" href="/check.html">Check a whole team</a></p><ol><li>List ten tasks the team did last week.</li><li>Score each one. It takes about a minute per task.</li><li>Move one task across the line. Hand off a task scoring 0 to 3 that people still do by hand, or take back a 7 or higher that AI has been finishing.</li></ol></section>
<div class="reading"><h2>Five factors</h2><p>Reversibility, verification, confidentiality, judgment and relationships. Each is scored 0–2.</p><p><b>Human accountability:</b> consequential decisions require explicit ownership even when a task receives a low score.</p></div>"""


def human_page():
    write(ROOT / "human-line" / "index.html", shell(
        "The Human Line by Kunal Mukherjee",
        "A decision framework for when to hand a task to AI, work together, or retain human control.",
        f"{SITE}/human-line/",
        HUMAN_LINE_BODY,
        extra_script='<script src="/v54.js"></script>',
    ))


def about_page():
    body = pagehead("About the publisher", "Kunal Mukherjee", BIO)
    body += """<div class="reading"><p>He has 22 years across media, technology, AI, and startup ecosystems.</p><h2>Why this site exists</h2><p>My belief is that AI should make people more capable, not simply make them faster. I explore the opportunities and the difficult questions AI creates for careers, businesses and families.</p><h2>Career</h2><ul class="career"><li><time>2024</time><span><b>GIFT City</b> Head of Marketing (Jun 2024 to Oct 2024)</span></li><li><time>2023 to 2024</time><span><b>Ikonz Studios</b> Head of Business Development</span></li><li><time>2021 to 2023</time><span><b>Kool Kanya</b> Chief Operating Officer</span></li><li><time>2020 to 2021</time><span><b>MomsKnowBest</b> Co-founder</span></li><li><time>2018 to 2020</time><span><b>TotallyAwesome</b> Country Director, India</span></li><li><time>2017 to 2018</time><span><b>K&amp;U Designer Wear</b> Chief Operating Officer</span></li><li><time>2017</time><span><b>Emotix</b> VP Product and Go-to-Market</span></li><li><time>2013 to 2017</time><span><b>The Walt Disney Company (Disney Interactive)</b> Head of Brand Marketing and Business Development</span></li><li><time>2009 to 2013</time><span><b>UTV</b> Head of Marketing, then VP</span></li><li><time>2006 to 2009</time><span><b>Zoom TV</b> Head of Marketing</span></li><li><time>2004 to 2006</time><span><b>TAM Media Research</b> Group Brand Manager</span></li></ul><p>VP Product and Go-to-Market at Emotix. Career also includes UTV and Zoom TV. MICA, 2004.</p><p><a href="/contact/">Work with Kunal</a></p><h2>What I publish</h2><p>What the AI!? is the weekly newsletter. The Human Line by Kunal Mukherjee is a framework for human judgment and AI. The site also publishes daily analysis, free tools, prompts and learning resources.</p></div>"""
    write(ROOT / "about" / "index.html", shell("About Kunal Mukherjee | kunalai.in", BIO, f"{SITE}/about/", body))


def search_page(stories):
    items = []
    for story in stories:
        items.append({
            "title": story["headline"],
            "desc": story.get("dek") or "",
            "kind": BEAT_LABEL.get(story.get("beat"), ""),
            "html": article(story),
        })
    for name, icon, url, group, desc in TOOLS:
        items.append({
            "title": name,
            "desc": desc,
            "kind": group,
            "html": (
                f'<a class="tool" href="{E(url)}"><span class="tool-icon">{icon}</span>'
                f'<span class="tag">{E(group)}</span><h2>{E(name)}</h2><p>{E(desc)}</p>'
                f'<span class="link">Explore →</span></a>'
            ),
        })
    body = pagehead("Explore", "Search KunalAI", "Search the stories and tools on kunalai.in.")
    body += '<section class="section">' + heading("Results") + '<div class="searchbar"><input id="searchInput" placeholder="Try jobs, brands, family, prompts…" aria-label="Search content" autofocus></div><div id="searchResults" class="grid"></div></section>'
    body += f'<script type="application/json" id="searchIndex">{json.dumps(items, ensure_ascii=False)}</script>'
    write(ROOT / "search" / "index.html", shell("Search | kunalai.in", "Search stories and tools on kunalai.in.", f"{SITE}/search/", body))


def standards_page():
    body = pagehead("Standards", "Standards", PROMISE)
    body += """<div class="reading"><h2>What this site is</h2><p>kunalai.in is consumer-first AI journalism. Kunal Mukherjee is the author and interpreter.</p><h2>Evidence grades</h2><p><b>A:</b> Primary source plus independent corroboration, or an official primary source. <b>B:</b> Primary source only. <b>C:</b> Unverified. Never published.</p><h2>Corrections</h2><p>Fixes appear on the story and on <a href="/corrections/">the corrections page</a>.</p></div>"""
    write(ROOT / "standards" / "index.html", shell("Standards | kunalai.in", "How kunalai.in reports, grades evidence and corrects mistakes.", f"{SITE}/standards/", body))


def corrections_page():
    rows = all_corrections()
    if rows:
        listing = "<ul>" + "".join(
            f"<li><b>{E(r.get('story_id',''))}</b> · {time_html(r.get('at'), with_time=True)}<br>{E(r.get('note',''))}</li>"
            for r in rows
        ) + "</ul>"
    else:
        listing = "<p>No corrections so far.</p>"
    body = pagehead("Corrections", "Corrections", "We fix errors on the story, with the date, and list every fix here.")
    body += f'<div class="reading">{listing}<p>Seen a mistake? Write to <a href="mailto:kunalai.in@gmail.com?subject=Correction">kunalai.in@gmail.com</a>.</p></div>'
    write(ROOT / "corrections" / "index.html", shell("Corrections | kunalai.in", "Corrections log for kunalai.in.", f"{SITE}/corrections/", body))


STORY_REDIRECTS = {
    "google-deepmind-publishes-a-post-on-gemini-titanium-and-frontier-cyber": "/today/",
    "wired-warns-ai-agents-could-raise-new-privacy-risks-beyond-targeted-ad": "/today/",
    "google-deepmind-releases-gemini-live-and-gemini-live-duplex-for-natura": "/today/",
    "sony-confirms-playstation-account-data-has-been-used-to-train-ai-syste": "/stories/sony-playstation-policy-allows-ai-training-on-account-data/",
}


def redirects():
    pairs = [
        (ROOT / "what-the-ai" / "index.html", f"{SITE}/newsletter/", "/newsletter/", "What the AI!?"),
        (ROOT / "standards.html", f"{SITE}/standards/", "/standards/", "Standards"),
        (ROOT / "about.html", f"{SITE}/about/", "/about/", "About Kunal Mukherjee"),
        (ROOT / "conversations.html", f"{SITE}/conversations/", "/conversations/", "Conversations"),
    ]
    for path, canonical, target, title in pairs:
        write(path, redirect_page(canonical, target, title))
    for slug, target in STORY_REDIRECTS.items():
        title = "This story has moved"
        write(ROOT / "stories" / slug / "index.html", redirect_page(f"{SITE}{target}", target, title))
        write(ROOT / "stories" / f"{slug}.html", redirect_page(f"{SITE}{target}", target, title))


def update_sitemap(stories):
    urls = [
        "/", "/work-money/", "/brands-business/", "/life-trust/", "/conversations/",
        "/newsletter/", "/tools/", "/learn/", "/about/", "/standards/", "/corrections/",
        "/tools.html", "/today/", "/human-line/", "/human-line.html", "/search/", "/brain-gym/", "/built/",
    ]
    urls += [story_url(s) for s in stories]
    for path in sorted((ROOT / "newsletter").glob("*.html")):
        if path.name != "index.html":
            urls.append(f"/newsletter/{path.name}")
    for path in sorted((ROOT / "stories").glob("*.html")):
        if path.stem in STORY_REDIRECTS:
            continue
        urls.append(f"/stories/{path.name}")
    today = dt.date.today().isoformat()
    body = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    old = (ROOT / "sitemap.xml").read_text(encoding="utf-8") if (ROOT / "sitemap.xml").exists() else ""
    extra = []
    for loc in re.findall(r"<loc>(.*?)</loc>", old):
        path = loc.replace(SITE, "") or "/"
        if path not in urls:
            extra.append(loc)
    body += "".join(f"<url><loc>{E(u)}</loc><lastmod>{today}</lastmod></url>" for u in extra)
    write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


def same_day(left, right):
    return str(left or "")[:10] == str(right or "")[:10] and bool(str(left or "")[:10])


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
        f"- [How to save yourself in an AI world]({SITE}/learn/ai-safety/): a free 10-minute AI safety check with two prompts.",
        f"- [Newsletter]({SITE}/newsletter/)",
        f"- [About]({SITE}/about/)",
        "",
        "## Latest stories",
    ]
    for story in stories[:20]:
        lines.append(f"- [{story['headline']}]({SITE}{story_url(story)})")
    lines += ["", "Framework: The Human Line by Kunal Mukherjee.", "Newsletter: What the AI!? by Kunal Mukherjee.", ""]
    write(ROOT / "llms.txt", "\n".join(lines))


def saturday_from_stories(stories):
    today = dt.datetime.now(IST).date()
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
        f"title: What the AI!? for the week of {today.isoformat()}",
        f"date: {today.isoformat()}",
        "topic: Weekly",
        "summary: One important idea from the week's stories, with a human point of view.",
        "---",
        "",
    ]
    for story in chosen[:6]:
        lines += [f"## {story['headline']}", "", story.get("dek") or "", "", f"What you can do: {story.get('takeaway')}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def build_editorial():
    stories = published_stories()
    attach_story_images(stories)
    saturday_from_stories(stories)
    if not stories:
        raise SystemExit("no published stories")
    homepage(stories)
    today_page(stories)
    for beat in ("work-money", "brands-business", "life-trust"):
        beat_page(stories, beat)
    for story in stories:
        story_page(story, stories)
    conversations(stories)
    newsletter_archive()
    tools_page()
    human_page()
    about_page()
    search_page(stories)
    standards_page()
    corrections_page()
    redirects()
    update_sitemap(stories)
    update_feed(stories)
    update_llms(stories)
    print(f"editorial build: {len(stories)} stories")


if __name__ == "__main__":
    build_editorial()
