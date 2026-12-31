#!/usr/bin/env python3
"""Magazine-grade What the AI!? hub and issue pages for the v5.4 site."""
from __future__ import annotations

import html
import re
import unicodedata

E = html.escape

SUBSTACK = "https://vadersasaint.substack.com"
LINKEDIN = "https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7396425243105329152"

FREE_TOOLS = [
    ("/tools.html", "Free Tools", "The full set of practical tools."),
    ("/brain-gym.html", "The 10-Minute Brain Gym", "Train the thinking AI cannot replace."),
    ("/job-score.html", "Score your job", "See where AI is changing your week."),
    ("/learn/", "Learn by doing", "Practise on work you already have."),
]


def clean_text(text):
    text = unicodedata.normalize("NFKC", str(text or ""))
    return text.replace("\u2014", ", ").replace("\u2013", " to ")


def issue_href(it):
    slug = it.get("slug") or ""
    return f"/newsletter/{slug}.html" if slug else (it.get("external") or "/what-the-ai/")


def public_src(path):
    path = (path or "").strip()
    if not path:
        return ""
    if path.startswith(("http://", "https://", "/")):
        return path
    return "/" + path.lstrip("./")


def nice_day(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def minutes_of(it):
    if it.get("minutes"):
        return max(1, int(it["minutes"]))
    return 5


def takeaways_of(it):
    raw = it.get("takeaways") or ""
    bits = [clean_text(x).strip() for x in raw.split("|") if clean_text(x).strip()]
    if len(bits) >= 2:
        return bits[:3]
    summary = clean_text(it.get("summary") or "")
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", summary) if p.strip()]
    while len(parts) < 3 and summary:
        parts.append(summary)
        break
    return (bits + parts)[:3] or [clean_text(it.get("title") or "Read this issue.")]


def two_line_deck(text):
    text = clean_text(text).strip()
    if len(text) <= 160:
        return text
    cut = text[:160].rsplit(" ", 1)[0]
    return cut.rstrip(".,;:") + "."


def enhance_html(body):
    """Turn plain markdown HTML into magazine modules."""
    body = body or ""
    n = {"h": 0}

    def heading(m):
        n["h"] += 1
        label = f"{n['h']:02d}"
        inner = re.sub(r"^\s*\d+\s*[|:.\-]\s*", "", m.group(1))
        return (
            f'<h2 class="nl-h" id="s{n["h"]}">'
            f'<span class="nl-hn">{label}</span>'
            f'<span class="nl-ht">{inner}</span></h2>'
        )

    body = re.sub(r"<h2>(.*?)</h2>", heading, body, flags=re.S)
    body = re.sub(
        r"<blockquote>\s*(.*?)\s*</blockquote>",
        r'<figure class="nl-pull"><blockquote>\1</blockquote></figure>',
        body,
        flags=re.S,
    )
    body = re.sub(
        r"<p><strong>What it means:</strong>",
        r'<p class="nl-note nl-means"><strong>What it means:</strong>',
        body,
    )
    body = re.sub(
        r"<p><strong>What to watch in 2027:</strong>",
        r'<p class="nl-note nl-watch"><strong>What to watch in 2027:</strong>',
        body,
    )
    body = re.sub(r"<pre>", '<pre class="nl-prompt">', body)
    return body


def fallback_body(it):
    summary = E(clean_text(it.get("summary") or it.get("title") or ""))
    href = it.get("external") or it.get("linkedin") or ""
    extra = ""
    if href:
        extra = (
            f'<p><a class="bt p" href="{E(href)}" target="_blank" rel="noopener">'
            "Read the original issue</a></p>"
        )
    return f"<p>{summary}</p>{extra}"


def cover_visual(it, large=False):
    no = int(it.get("no") or 0)
    topic = E(clean_text(it.get("topic") or "What the AI!?"))
    cls = "nl-cover lg" if large else "nl-cover"
    cover = public_src(it.get("cover") or "")
    if cover:
        return (
            f'<div class="{cls} has-art">'
            f'<img src="{E(cover)}" alt="">'
            f"</div>"
        )
    return (
        f'<div class="{cls}" aria-hidden="true">'
        f'<span class="nl-cover-k">Issue</span>'
        f'<b>{no:02d}</b>'
        f'<span class="nl-cover-t">{topic}</span>'
        f"</div>"
    )


def render_hub(issues):
    latest = issues[0] if issues else None
    featured = ""
    if latest:
        href = issue_href(latest)
        featured = f"""<section class="w nl-feature">
<a class="nl-feature-card" href="{E(href)}">
{cover_visual(latest, large=True)}
<div class="nl-feature-copy">
<p class="nl-kicker">Latest issue · {E(nice_day(latest["date"]))} · {minutes_of(latest)} min read</p>
<h2>{E(clean_text(latest["title"]))}</h2>
<p class="nl-deck2">{E(two_line_deck(latest.get("summary") or ""))}</p>
<span class="bt p">Read issue</span>
</div></a></section>"""

    rows = []
    for it in issues:
        href = issue_href(it)
        take = E(two_line_deck(it.get("summary") or ""))
        rows.append(
            f'<a class="nl-arch" href="{E(href)}" data-s="{E((it["title"] + " " + (it.get("summary") or "")).lower())}">'
            f'<span class="nl-arch-no">{int(it["no"]):02d}</span>'
            f'<span class="nl-arch-copy"><b>{E(clean_text(it["title"]))}</b>'
            f'<span class="nl-arch-take">{take}</span>'
            f'<span class="m">{E(nice_day(it["date"]))} · {minutes_of(it)} min read</span></span></a>'
        )

    return f"""<div class="nl-hub">
<header class="w nl-mast" id="get">
<p class="nl-kicker">The Saturday newsletter</p>
<h1>What the AI!?</h1>
<p class="nl-byline">by Kunal Mukherjee</p>
<p class="deck">A weekly letter on what AI changes for people, brands and businesses. Five minutes, every Saturday, free.</p>
<div class="bts nl-sub">
<a class="bt p" href="{SUBSTACK}" target="_blank" rel="noopener">Get it by email</a>
<a class="bt" href="{LINKEDIN}" target="_blank" rel="noopener">Get it on LinkedIn</a>
</div>
</header>
{featured}
<section class="sec w" id="archive">
<div class="hd"><h2>Every issue</h2><p class="m">{len(issues)} published</p></div>
<p class="nl-searchhint">Find an issue by title or takeaway with <button type="button" class="nl-searchbtn" data-open="find">site search</button>.</p>
<div class="nl-archive">{"".join(rows)}</div>
</section>
<section class="nl-follow"><div class="w">
<p class="nl-kicker">Subscribe</p>
<h2>Get What the AI!? every Saturday</h2>
<p>One human perspective on an AI world. Think, Learn, Do.</p>
<div class="bts">
<a class="bt p" href="{SUBSTACK}" target="_blank" rel="noopener">Subscribe on Substack</a>
<a class="bt" href="{LINKEDIN}" target="_blank" rel="noopener">Follow on LinkedIn</a>
</div>
</div></section>
</div>"""


def render_issue(it, issues):
    href = issue_href(it)
    idx = next((i for i, x in enumerate(issues) if issue_href(x) == href), 0)
    newer = issues[idx - 1] if idx > 0 else None
    older = issues[idx + 1] if idx + 1 < len(issues) else None
    takes = "".join(f"<li>{E(t)}</li>" for t in takeaways_of(it))
    body = enhance_html(it.get("html") or "") or fallback_body(it)
    orig = ""
    src = it.get("linkedin") or it.get("external")
    if src:
        orig = (
            f'<p class="nl-orig">Also published on '
            f'<a href="{E(src)}" target="_blank" rel="noopener">LinkedIn</a>'
            f' and <a href="{SUBSTACK}" target="_blank" rel="noopener">Substack</a>.</p>'
        )
    cover = public_src(it.get("cover") or "")
    hero = ""
    if cover:
        alt = E(clean_text(it.get("title") or "What the AI!?"))
        hero = (
            f'<div class="w"><figure class="nl-hero">'
            f'<img src="{E(cover)}" alt="{alt}" fetchpriority="high">'
            f"</figure></div>\n"
        )
        body = re.sub(
            r"<p><em>([^<]*<a\b.*?)</em></p>",
            r'<p class="nl-cite"><em>\1</em></p>',
            body,
            flags=re.S,
        )

    def pager(item, label):
        if not item:
            return f'<span class="nl-pager-empty">{label}</span>'
        return (
            f'<a href="{E(issue_href(item))}"><span class="m">{label}</span>'
            f'<b>{E(clean_text(item["title"]))}</b></a>'
        )

    tools = "".join(
        f'<a href="{E(u)}"><b>{E(t)}</b><span>{E(d)}</span></a>' for u, t, d in FREE_TOOLS
    )
    header = (
        '<header class="w nl-issue-head">\n'
        f'<p class="nl-badge"><a href="/what-the-ai/">What the AI!?</a> · Issue {int(it["no"]):02d}</p>\n'
        f'<h1>{E(clean_text(it["title"]))}</h1>\n'
        f'<p class="deck">{E(clean_text(it.get("summary") or ""))}</p>\n'
        f'<p class="nl-meta"><span>Kunal Mukherjee</span><span>{E(nice_day(it["date"]))}</span>'
        f'<span>{minutes_of(it)} min read</span></p>\n'
        "</header>\n"
    )
    # Issue 19's cover already carries the headline. Lead with the cover, then the title.
    cover_first = bool(hero) and int(it.get("no") or 0) == 19
    lead = (hero + header) if cover_first else (header + hero)
    article_class = "nl-issue nl-issue-cover-first" if cover_first else "nl-issue"
    return f"""<div class="nl-progress" aria-hidden="true"><i></i></div>
<article class="{article_class}">
{lead}<div class="w nl-read">
<aside class="nl-thirty" aria-labelledby="in30">
<p class="nl-kicker" id="in30">In 30 seconds</p>
<ol>{takes}</ol>
</aside>
<div class="nl-prose">{body}</div>
{orig}
<aside class="nl-line">
<p class="nl-kicker">The Human Line by Kunal Mukherjee</p>
<p>Decide what to hand to AI, what to share, and what to keep.</p>
<a href="/human-line.html">Score your own workflow with The Human Line →</a>
</aside>
<nav class="nl-pager" aria-label="More issues">
{pager(older, "Previous issue")}
{pager(newer, "Next issue")}
</nav>
<section class="nl-tools" aria-labelledby="nl-tools-h">
<h2 id="nl-tools-h">Free Tools</h2>
<div class="nl-tools-grid">{tools}</div>
</section>
</div>
</article>"""
