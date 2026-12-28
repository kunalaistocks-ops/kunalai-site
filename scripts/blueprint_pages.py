#!/usr/bin/env python3
"""The public pages of Master Build Blueprint v2.0: homepage, Today, stories, Standards, Said vs Happened, Conversations.

Each function returns the page body. v54_build.shell() adds the shared header, menu and footer.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re

import editorial as ed
import media
from edition import as_text, block



def E(text):
    """Escape for HTML, and keep an amount such as Rs 500 on one line."""
    return re.sub(r"\bRs (?=\d)", "Rs\u00a0", html.escape(str(text)))


SITE = "https://kunalai.in"
EMAIL = "kunalai.in@gmail.com"

def U(url):
    """An outside address, only if it is a web address. Anything else becomes a dead link, never a script."""
    return html.escape(url) if str(url or "").startswith(("https://", "http://")) else "#"


ICON = {
    "save": '<path d="M6 3.5h12v17l-6-4.6-6 4.6z"/>',
    "share": '<path d="M12 15V3.5M7.5 8 12 3.5 16.5 8M5 12.5v8h14v-8"/>',
    "down": '<path d="m6 9.5 6 6 6-6"/>',
    "out": '<path d="M9 5H5v14h14v-4M13 4.5h6.5v6.5M19 5l-8.5 8.5"/>',
    "next": '<path d="M5 12h13.5M13 6.5l5.5 5.5-5.5 5.5"/>',
}


def icon(name, size=20):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" aria-hidden="true">{ICON[name]}</svg>'


def save_btn(url, title, kind="Story", sub=""):
    return (f'<button class="sv" type="button" data-save="{E(url)}" data-st="{E(title)}" data-sk="{E(kind)}" data-sd="{E(sub)}" '
            f'aria-pressed="false" aria-label="Save: {E(title)}">{icon("save")}<span>Save</span></button>')


def chip(label):
    return f'<span class="x-chip">{E(label)}</span>'


def paras(text):
    return "".join(f"<p>{E(p.strip())}</p>" for p in as_text(text).split("\n\n") if p.strip())


def src_items(sources):
    rows = []
    for s in sources:
        date = ed.day(s.get("date")) or "undated page"
        rows.append(f'<li><a href="{U(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a>'
                    f'<span>{E(s.get("title") or "")}. {date[0].upper() + date[1:]}.</span></li>')
    return "".join(rows)


def sources(item):
    """The count opens the list, so the publisher is one tap away from every card."""
    src = item["source_list"]
    return (f'<details class="x-src"><summary>{ed.sources_label(src)}{icon("down", 16)}</summary>'
            f'<ul>{src_items(src)}</ul></details>')


def tags(item):
    return E(" ".join(item["tags"]))


def fixes(item):
    return "".join(f'<li><time datetime="{E(c["when"])}">{ed.day(c["when"])}{", " + ed.clock(c["when"]) if ed.clock(c["when"]) else ""}</time> {E(c["what_changed"])} {E(c.get("why") or "")}</li>'
                   for c in item.get("fixes") or [])


def stale(e):
    """True when the newest approved edition is older than the day the site was built."""
    return e.get("as_of", e["date"]) > e["date"]


# ---------- Cards ----------
def daily_card(s, preview=False):
    take = ""
    if s.get("kunals_take"):
        take = f'<p class="x-take"><b>Kunal\u2019s take.</b> {E(s["kunals_take"])}</p>'
    elif preview:
        take = '<p class="x-take x-wait"><b>Kunal\u2019s take.</b> Waiting for Kunal. This line stays off the live site until he writes it.</p>'
    changes = f'<p class="x-one-w"><b>What it changes for you.</b> {E(s["what_it_changes"])}</p>' if s.get("what_it_changes") else ""
    return f"""<article class="x-one" data-id="{E(s["url"])}">
<a class="x-shot" href="{E(s["url"])}" tabindex="-1" aria-hidden="true">{media.card(s, "(min-width:1240px) 780px, (min-width:1000px) 64vw, (min-width:660px) 100vw, 68vw", True)}</a>
<div class="x-slab"><p class="x-lab"><b>The Daily One</b><span>{E(s["section"])}</span></p>
<h2><a href="{E(s["url"])}">{E(s["headline"])}</a></h2>
{changes}{take}
<div class="x-ft"><span class="x-m">{s["minutes"]} min read</span>{sources(s)}{save_btn(s["url"], s["headline"], "The Daily One", s.get("deck", ""))}</div></div>
</article>"""


def story_card(s, level="h3", sizes="(min-width:1000px) 370px, (min-width:660px) 46vw, 68vw"):
    return f"""<article class="x-st" data-t="{tags(s)}" data-id="{E(s["url"])}" data-o="{s["order"]}">
<a class="x-shot" href="{E(s["url"])}" tabindex="-1" aria-hidden="true">{media.card(s, sizes)}</a>
<div class="x-tx"><p class="x-lab">{chip(s["label"])}<span>{E(s["section"])}</span></p>
<{level}><a href="{E(s["url"])}">{E(s["headline"])}</a></{level}>
<p class="x-ch">{E(s.get("what_it_changes") or s.get("deck") or "")}</p></div>
<div class="x-ft"><span class="x-m">{s["minutes"]} min</span>{sources(s)}{save_btn(s["url"], s["headline"], "Story", s.get("deck", ""))}</div>
</article>"""


def brief_card(b):
    clips = "".join(media.video_figure(m) for m in b.get("media") or [] if m["type"] == "embed")
    return f"""<details class="nb x-br" id="{E(b["id"])}" data-t="{tags(b)}" data-id="{E(b["url"])}" data-o="{b["order"]}">
<summary>{media.card(b, "112px", square=True)}<span class="x-bh"><span class="x-lab">{chip("Brief")}<span>{E(b["section"])}</span><span>{ed.sources_label(b["source_list"])}</span></span>
<b>{E(b["headline"])}</b></span>{icon("down")}</summary>
<div class="x-bb"><p>{E(b["summary"])}</p><p class="x-ch"><b>What it changes.</b> {E(b["what_it_changes"])}</p>{clips}<ul class="x-sl">{src_items(b["source_list"])}</ul>
{f'<p class="x-m"><b>Corrected.</b></p><ul class="x-fix">{fixes(b)}</ul>' if b.get("fixes") else ""}<p class="x-how">{E(b["how_made"])}</p>{save_btn(b["url"], b["headline"], "Brief", b["section"])}</div></details>"""


def pill(status):
    kind = "open" if status not in ed.CLOSED else "shut"
    return f'<span class="x-pill x-{kind}">{E(status)}</span>'


def claim_words(o):
    if o.get("words_are") == "quotation":
        return f"\u201c{E(o['exact_words'].strip())}\u201d"
    return E(o["exact_words"].strip().rstrip(".")) + "."


def first_name_line(o):
    note = "" if o.get("words_are") == "quotation" else f". Wording by {E(o['source_name'].split(', ')[0])}"
    return f"{E(o['speaker'])}, {ed.day(o['date_said'])}{note}"


def tracker_card(entries, pick=None, heading="Said vs Happened", clip=None, today_=None):
    if not entries:
        return ""
    e = next((x for x in entries if x["tracker_id"] == pick), entries[0])
    o = e["original"]
    soon = soonest(entries)
    more = f"{len(entries)} dated predictions."
    if soon:
        n = sum(x["deadline"] == soon for x in entries if x["status"] not in ed.CLOSED)
        more += f" {'One closes' if n == 1 else str(n) + ' close'} on {ed.day(soon)}."
    return f"""<section class="x-svh" aria-labelledby="svh-h"><div class="x-hd"><h2 id="svh-h">{E(heading)}</h2>{pill(e["status"])}</div>
<div class="x-sv2"><div><p class="x-claim">{claim_words(o)}</p><p class="x-m">{first_name_line(o)}. Deadline {ed.day(e["deadline"])}.</p></div>
{f'<figure>{media.loop(clip)}<figcaption class="x-m">{E(clip.get("caption") or "")}</figcaption></figure>' if clip else f'<figure>{media.still(e)}</figure>'}</div>
{bar(e, today_) if today_ else ""}
<a class="x-go" href="/next-24-months.html"><span>{more} See the scoreboard</span>{icon("next")}</a></section>"""


def soonest(entries):
    open_ = [e["deadline"] for e in entries if e["status"] not in ed.CLOSED]
    return min(open_) if open_ else None


# ---------- Home ----------
FILTERS = [("all", "All"), ("careers", "Work"), ("business", "Business"), ("money", "Decisions"), ("family", "Life")]

IMPACT = {"Work": "Work", "Business": "Business", "Money": "Decisions", "Life and family": "Life"}


def impact_label(section):
    return IMPACT.get(section, section or "Work")


def compact_story(s, feature=False):
    change = s.get("what_it_changes") or s.get("deck") or ""
    sizes = "(min-width:1000px) 640px, 100vw" if feature else "(min-width:1000px) 360px, (min-width:660px) 46vw, 100vw"
    klass = "x-st hit feature" if feature else "x-st hit"
    return f"""<article class="{klass}" data-t="{tags(s)}" data-id="{E(s["url"])}" data-o="{s.get("order", 99)}">
<a class="x-shot" href="{E(s["url"])}" tabindex="-1" aria-hidden="true">{media.card(s, sizes, feature)}</a>
<div class="hit-body">
<p class="x-lab"><span class="x-chip">{E(impact_label(s.get("section")))}</span></p>
<h3><a href="{E(s["url"])}">{E(s["headline"])}</a></h3>
<p class="x-ch"><b>What it changes for you.</b> {E(change)}</p>
</div>
</article>"""


def daily_hero(s, preview=False, edition_note=""):
    take = ""
    if s.get("kunals_take"):
        take = f'<p class="hero-take"><b>Kunal’s take.</b> {E(s["kunals_take"])}</p>'
    elif preview:
        take = '<p class="hero-take x-wait"><b>Kunal’s take.</b> Waiting for Kunal. This line stays off the live site until he writes it.</p>'
    changes = f'<p class="hero-change"><b>What it changes for you.</b> {E(s["what_it_changes"])}</p>' if s.get("what_it_changes") else ""
    return f"""<section class="hero-daily" aria-labelledby="daily-h">
<div class="hero-cover">{media.card(s, "(min-width:1240px) 1280px, 100vw", True)}</div>
<div class="w hero-stage">
<p class="hero-kicker">Human + AI · Daily impact</p>
<p class="hero-meta">{E(edition_note)} · The Daily One · {E(impact_label(s.get("section")))}</p>
<h1 id="daily-h"><a href="{E(s["url"])}">{E(s["headline"])}</a></h1>
<aside class="hero-callout">
{changes}{take}
<p class="hero-acts"><a class="x-btn" href="{E(s["url"])}">Read the story</a><a class="x-txt" href="/today/">Full edition</a></p>
</aside>
</div>
</section>"""


def filters(label):
    return (f'<div class="x-fil" role="group" aria-label="{E(label)}">'
            + "".join(f'<button type="button" data-int="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in FILTERS)
            + "</div>")


TOOLS = [("/check.html", "The Human Line Check", "Who should own this task: a person, AI, or both?"),
         ("/job-score.html", "Score your job", "Ten questions on your week, two scores."),
         ("/buffett.html", "The Buffett Check", "Test a money decision before you make it."),
         ("/prompts.html", "Prompt Packs", "Free prompts, grouped by role.")]


def shorts_band():
    rows = media.shorts()
    if not rows:
        return ""
    return f"""<section class="x-band" aria-labelledby="sh-h"><div class="x-hd"><div><h2 id="sh-h">What the AI!? in 30 seconds</h2><p>One new AI tool a day, shown and explained by Kunal.</p></div><a class="x-txt" href="https://www.youtube.com/@whattheai2027" target="_blank" rel="noopener">All shorts</a></div>
<ul class="x-reel" tabindex="0" aria-label="Kunal\u2019s newest shorts">{"".join(media.short_tile(r, n) for n, r in enumerate(rows))}</ul></section>"""


def watch_band(e):
    rows = media.watch(e)
    if not rows:
        return ""
    def one(n, m, it):
        by = f'{E(m["credit"])}, on YouTube'
        return (f'<li>{media.player(m)}<div><h3>{E(m.get("title") or m["alt"])}</h3><p class="x-m">{by}</p>'
                f'<a class="x-with" href="{E(it["url"])}"><span>{"Brief" if it["label"] == "Brief" else "Story"}: {E(it["headline"])}</span></a></div></li>')
    return f"""<section class="w x-watch" aria-labelledby="wa-h"><div class="x-hd"><div><h2 id="wa-h">Watch the source</h2><p class="x-m">Official videos that go with today\u2019s news. Nothing plays until you press play.</p></div></div>
<ul class="x-wl">{"".join(one(n, m, it) for n, (m, it) in enumerate(rows))}</ul></section>"""


def home(e, key_developments, preview=False):
    one = e.get("daily_one")
    st = e["stories"][:6]
    st = [{**s, "order": n} for n, s in enumerate(st, 1)]
    latest = e.get("latest_issue") or {}
    latest_href = latest.get("href") or "/what-the-ai/"
    latest_title = latest.get("title") or "Read the latest issue"
    edition_note = ("Latest edition, " if stale(e) else "") + ed.day(e["date"])
    cards = "".join(compact_story(s, feature=(n == 0)) for n, s in enumerate(st))
    hero = daily_hero(one, preview, edition_note) if one else """<section class="w brief"><h1>Human + AI daily impact</h1><p>Today’s edition will appear here after the morning rebuild.</p></section>"""
    return f"""<div class="discovery-page x-home">
{hero}
<section class="w brief" aria-labelledby="dev-h">
<div class="x-hd"><div><h2 id="dev-h">Latest developments that impact humans</h2><p class="x-m">A short set, tagged by what they change for you.</p></div><a class="x-txt" href="/today/">All of today’s stories</a></div>
<div class="x-fr">{filters("Show developments by impact")}<span class="x-m" id="discovery-count" aria-live="polite">{len(st)} {"story" if len(st) == 1 else "stories"}</span></div>
<div id="ss" class="bento">{cards}</div>
<p class="x-none" data-none="ss" hidden>No story in this section today. The full edition may have one.</p>
</section>
<section class="doors-band" aria-labelledby="doors-h">
<div class="w">
<div class="x-hd"><div><h2 id="doors-h">Three doors</h2><p>Try the framework, read the letter, or open a free tool.</p></div></div>
<div class="doors">
<article class="door">
<p class="k">Framework</p>
<h3>The Human Line by Kunal Mukherjee</h3>
<p>Score a task from 0 to 10. Draw the line.</p>
<div class="scale" aria-hidden="true"><i></i><i></i><i></i></div>
<ol class="score-preview"><li><b>0–3</b> Hand it off</li><li><b>4–6</b> Team up</li><li><b>7–10</b> Hold it yourself</li></ol>
<a class="x-btn" href="/human-line.html">Open the scorer</a>
</article>
<article class="door">
<p class="k">Newsletter</p>
<h3>What the AI!?</h3>
<p>A weekly letter on practical AI for non-technical managers.</p>
<p class="issue-card"><a href="{E(latest_href)}">{E(latest_title)}</a></p>
<p class="id-acts"><a class="x-btn" href="https://vadersasaint.substack.com" target="_blank" rel="noopener">Subscribe on Substack</a><a class="x-btn x-ghost" href="https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7396425243105329152" target="_blank" rel="noopener">Follow on LinkedIn</a></p>
</article>
<article class="door">
<p class="k">Utilities</p>
<h3>Free Tools</h3>
<p>Login-free tools for work, thinking, money and family.</p>
<ul class="tool-mini"><li><a href="/human-line.html">The Human Line by Kunal Mukherjee</a></li><li><a href="/job-score.html">Score your job</a></li><li><a href="/brain-gym.html">The 10-Minute Brain Gym</a></li><li><a href="/buffett.html">The Buffett Check</a></li></ul>
<a class="x-btn" href="/tools.html">See the full catalogue</a>
</article>
</div>
</div>
</section>
<section class="w author-card" aria-labelledby="about-h">
<img src="/assets/kunal-mukherjee.jpg" alt="Kunal Mukherjee" width="112" height="112">
<div>
<p class="k">Behind kunalai.in</p>
<h2 id="about-h">About Kunal</h2>
<p>Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter <i>What the AI!?</i> on practical AI for non-technical managers, and created <i>The Human Line by Kunal Mukherjee</i>.</p>
<p class="id-acts"><a class="x-btn" href="/about/">About Kunal</a><a class="x-btn x-ghost" href="/contact/">Work with Kunal</a></p>
</div>
</section>
</div>"""


# ---------- Today ----------
def today(e, key_developments, extra, past, preview=False, dated=False):
    st = ([e["daily_one"]] if e.get("daily_one") else []) + e["stories"]
    rows = "".join(story_card(s, "h2", "(min-width:660px) 300px, 100vw") for s in st)
    other = [p for p in past if p.get("date") and p["date"] != e["date"]][:14]
    earlier = ""
    if other:
        earlier = ('<section class="w x-sec" aria-labelledby="ea-h"><div class="x-hd"><h2 id="ea-h">Earlier editions</h2></div><ul class="x-days">'
                   + "".join(f'<li><a href="/today/{p["date"]}.html">{ed.day(p["date"])}</a></li>' for p in other) + "</ul></section>")
    n = len(st)
    title = f"AI news, {ed.day(e['date'])}" if dated else "The latest edition" if stale(e) else "Today in AI"
    return f"""<div class="discovery-page x-home"><div class="w pg x-pg"><h1>{title}</h1><p class="deck">{ed.day(e["date"])}. {n} {"story" if n == 1 else "stories"} and {len(e["briefs"])} briefs. One card for each event, with every source.</p></div>
<div class="w x-front"><div class="x-main">{filters("Show news about")}
<div class="x-grid x-list" id="ss">{rows}</div><p class="x-none" data-none="ss" hidden>No story in this section today.</p></div>
<section class="x-rail" aria-labelledby="br-h"><div class="x-hd"><h2 id="br-h">Briefs</h2><span class="x-m" id="discovery-brief-count" aria-live="polite">{len(e["briefs"])} briefs</span></div><div id="bs">{"".join(brief_card(b) for b in e["briefs"])}</div><p class="x-none" data-none="bs" hidden>No brief in this section today.</p></section></div>
{"" if dated else key_developments}{"" if dated else extra}{earlier}</div>"""


# ---------- Story ----------
def refs(b):
    r = b.get("source_refs") or []
    if not r:
        return ""
    links = ", ".join(f'<a href="#source-{n}">{n}</a>' for n in r)
    return f'<p class="x-ref">{"Source" if len(r) == 1 else "Sources"} {links}</p>'


def figure(f):
    """An original chart from the story's own numbers. Used only when the feed carries one."""
    if not f or not f.get("rows"):
        return ""
    top = max(float(r["value"]) for r in f["rows"]) or 1
    rows = "".join(f'<div class="x-bar"><dt>{E(r["label"])}</dt><dd><span class="x-bt"><i style="width:{100 * float(r["value"]) / top:.1f}%"></i></span><b>{E(r["show"])}</b></dd></div>' for r in f["rows"])
    return f'<figure class="x-fig v-ch"><figcaption>{E(f["title"])}</figcaption><dl>{rows}</dl><p class="x-ref">{E(f.get("note") or "")}</p></figure>'


def story(s, e, preview=False):
    when = s.get("published_at") or e["date"]
    line = [ed.day(when)]
    if s.get("updated_at"):
        same = ed.day(s["updated_at"]) == ed.day(when)
        at = [x for x in ("" if same else ed.day(s["updated_at"]), ed.clock(s["updated_at"])) if x]
        line.append("Updated " + ", ".join(at) if at else "")
    line += [f'{s["minutes"]} min read', f'<a href="#sources">{ed.sources_label(s["source_list"])}</a>']
    out = []
    for b in block(s, "what_happened"):
        out.append(f'<h2 id="q1">What happened</h2>{paras(b["text"])}{refs(b)}')
    out.append(figure(s.get("figure")))
    for b in block(s, "why_it_matters"):
        out.append(f'<h2 id="q2">Why it matters</h2>{paras(b["text"])}{refs(b)}')
    out.append(media.rest(s))
    aff = block(s, "how_it_affects_you")
    if aff:
        out.append('<h2 id="q3">How it affects you</h2>' + "".join(
            f'<div class="x-who">{"<h3>" + E(b["reader"]) + "</h3>" if b.get("reader") else ""}{paras(b["text"])}{refs(b)}</div>' for b in aff))
    if s.get("kunals_take"):
        out.append(f'<section class="x-tk" aria-label="Kunal\u2019s take"><h2>Kunal\u2019s take</h2>{paras(s["kunals_take"])}<p class="x-m">Kunal Mukherjee</p></section>')
    elif preview and s["label"] == "The Daily One":
        out.append('<section class="x-tk x-wait"><h2>Kunal\u2019s take</h2><p>Waiting for Kunal: two or three lines in his own words. On the live site this block does not appear until he writes it.</p></section>')
    for b in block(s, "what_you_can_do"):
        steps = b["text"] if isinstance(b["text"], list) else [b["text"]]
        out.append(f'<h2 id="q4">What you can do</h2><ol>{"".join(f"<li>{E(x)}</li>" for x in steps)}</ol>{refs(b)}')
    ai, keep = as_text((block(s, "give_to_ai") or [{}])[0].get("text")), as_text((block(s, "keep_for_yourself") or [{}])[0].get("text"))
    if ai or keep:
        out.append(f"""<div class="x-dk">{f'<section><h2>Give to AI</h2><p id="give">{E(ai)}</p><button class="x-btn x-ghost" type="button" data-copy="#give">Copy this prompt</button></section>' if ai else ""}{f'<section><h2>Keep for yourself</h2><p>{E(keep)}</p></section>' if keep else ""}</div>""")
    if s.get("unknowns"):
        out.append(f'<h2>What the sources do not say</h2>{paras(s["unknowns"])}')
    fix = fixes(s)
    src = "".join(f'<li id="source-{i}"><a href="{U(x["url"])}" target="_blank" rel="noopener">{E(x["publisher"])}</a><span>{E(x.get("title") or "")}. {ed.day(x.get("date")) or "Undated page"}.</span></li>' for i, x in enumerate(s["source_list"], 1))
    pool = ([e["daily_one"]] if e.get("daily_one") else []) + e["stories"]
    more = "".join(f'<li>{media.card(x, "112px", square=True)}<div><span class="x-m">{E(x["section"])}</span><a href="{E(x["url"])}">{E(x["headline"])}</a></div></li>' for x in pool if x["slug"] != s["slug"])
    line_tool = '<a class="x-go" href="/check.html"><span>Which tasks should your team hand to AI? Try The Human Line Check</span>' + icon("next") + "</a>" if s["section"] in ("Work", "Business") else ""
    return f"""<div class="w"><article class="x-art"><header class="pg">
<p class="x-lab">{chip(s["label"])}<a href="/today/">{E(s["section"])}</a></p>
<h1>{E(s["headline"])}</h1><p class="deck">{E(s.get("deck") or "")}</p></header>
{media.big_photo(s) or media.big_drawn(s)}
<div class="x-mt"><p class="x-meta">{"".join(f"<span>{x}</span>" for x in line if x)}</p>
<p class="x-how">{E(s["how_made"])} <a href="/standards.html#labels">What this means</a></p>
{f'<p class="x-disc"><b>Disclosure.</b> {E(s["disclosure"])}</p>' if s.get("disclosure") else ""}
<div class="x-acts">{save_btn(s["url"], s["headline"], s["label"], s.get("deck", ""))}<button class="sv" type="button" data-share="{E(s["url"])}" data-title="{E(s["headline"])}">{icon("share")}<span>Share</span></button></div></div>
<div class="ag"><div class="pr x-pr">{"".join(out)}{line_tool}
<section id="sources" class="x-end"><h2>Sources</h2><ol class="x-sn">{src}</ol></section>
<section id="corrections" class="x-end"><h2>Corrections</h2>{f'<ul class="x-fix">{fix}</ul>' if fix else "<p>None.</p>"}<p class="x-m">Seen a mistake? <a href="mailto:{EMAIL}?subject=Correction">Tell us</a>. Every fix is listed in the <a href="/standards.html#corrections">corrections log</a>.</p></section>
</div><aside class="as x-as" aria-labelledby="mo-h"><h2 id="mo-h">More from this edition</h2><ul>{more}</ul></aside></div></article></div>"""


def story_ld(s, e):
    url = SITE + s["url"]
    data = {"@context": "https://schema.org", "@type": "NewsArticle", "@id": url + "#article", "mainEntityOfPage": url,
            "headline": s["headline"][:110], "description": s.get("deck") or "", "inLanguage": "en-IN", "articleSection": s["section"],
            "datePublished": s.get("published_at") or e["date"], "dateModified": s.get("updated_at") or s.get("published_at") or e["date"],
            "isAccessibleForFree": True, "publisher": {"@id": SITE + "/#kunal"}, "isPartOf": {"@id": SITE + "/#site"},
            "publishingPrinciples": SITE + "/standards.html", "correction": SITE + "/standards.html#corrections",
            "citation": [{"@type": "CreativeWork", "name": x.get("title"), "url": x["url"], "publisher": x["publisher"]} for x in s["source_list"]]}
    if s.get("approver") or s.get("approved"):
        data["editor"] = {"@id": SITE + "/#kunal"}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


# ---------- Said vs Happened ----------
def bar(e, today_):
    a, b, t = (dt.date.fromisoformat(x[:10]) for x in (e["original"]["date_said"], _full(e["deadline"]), today_))
    done = max(0, min(100, 100 * (t - a).days / max(1, (b - a).days)))
    left = (b - t).days
    if e["status"] in ed.CLOSED:
        note = "Closed"
    elif left < 0:
        note = "Past its date, waiting for a ruling"
    elif left <= 60:
        note = f"{left} {'day' if left == 1 else 'days'} left"
    else:
        note = f"{round(left / 30.44)} months left" if left < 730 else f"{left / 365.25:.1f} years left".replace(".0 ", " ")
    return (f'<div class="x-time"><div class="x-track" aria-hidden="true"><i style="width:{done:.1f}%"></i></div>'
            f'<dl><div><dt>Said</dt><dd>{ed.day(e["original"]["date_said"], True)}</dd></div><div><dt>{note}</dt><dd></dd></div><div><dt>Deadline</dt><dd>{ed.day(e["deadline"], True) or E(e["deadline"])}</dd></div></dl></div>')


def _full(d):
    return d if len(d) >= 10 else d + "-28"


def entry(e, evidence, today_):
    o = e["original"]
    ev = "".join(f'<li><time datetime="{E(x["source_date"])}">{ed.day(x["source_date"], True)}</time><span>{E(x["what"])} <a href="{U(x["source_url"])}" target="_blank" rel="noopener">{E(x["source_name"])}</a></span></li>' for x in evidence)
    hist = "".join(f'<li>{ed.day(h["at"])}: {E(h["from"])} to {E(h["to"])}. {E(h["reason"])}</li>' for h in e.get("change_history") or [])
    st = "shut" if e["status"] in ed.CLOSED else "open"
    how = ed.how_made({"label": "Said vs Happened", "words_are": o.get("words_are"), "approved": e.get("approved")})
    late = "<p><b>Added after its deadline.</b> The test below was written once the date had passed.</p>" if o.get("frozen_at") and o["deadline"][:10] < o["frozen_at"][:10] else ""
    seen = f"Status reviewed {ed.day(e['status_reviewed_on'])}. " if e.get("approved") else f"Checked {ed.day(e['status_reviewed_on'])}. "
    return f"""<article class="x-en" id="{E(e["tracker_id"])}" data-state="{st}" data-t="{E(e.get("section_tag") or "")}">
<div class="x-eh">{pill(e["status"])}<span class="x-m">{E(e.get("section") or "")}</span></div>
<h3>{claim_words(o)}</h3>
<p class="x-by"><b>{E(o["speaker"])}</b>, {E(o["role"][0].lower() + o["role"][1:] if not o["role"].split()[0].isupper() else o["role"])}. {E(o["where"])}, {ed.day(o["date_said"])}. {"" if o.get("words_are") == "quotation" else "The wording is " + E(o["source_name"].split(", ")[0]) + "\u2019s, not a direct quotation. "}{E(o.get("context") or "")} <a href="{U(o["source_url"])}" target="_blank" rel="noopener">Read it at {E(o["source_name"])}</a></p>
{bar(e, today_)}
<p class="x-now">{E(e.get("status_reason") or "")}</p>
<details class="x-more"><summary><span>How it is judged, with evidence</span>{icon("down")}</summary><div>
<h4>How it is judged</h4>{late}<p>{E(o["how_judged"])}</p><p class="x-m">{E(o.get("window_text") or "")}</p>
<h4>Evidence log</h4>{f'<ul class="x-ev">{ev}</ul>' if ev else "<p>No dated evidence added yet.</p>"}
<h4>Changes</h4>{f"<ul>{hist}</ul>" if hist else "<p>None. The original is frozen: changes are added here, never written over it.</p>"}
<p class="x-how">{how}</p><p class="x-m">{seen}Next review {ed.day(e["next_review_date"])}. Entry {E(e["tracker_id"])}, fingerprint {E(e["original_hash"][:12])}.</p></div></details></article>"""


def tracker(e, preview=False):
    entries = e.get("tracker") or []
    ev = lambda x: x.get("evidence") or []
    today_ = e.get("as_of") or e["date"]
    openers = sorted([x for x in entries if x["status"] not in ed.CLOSED], key=lambda x: x["deadline"])
    shut = sorted([x for x in entries if x["status"] in ed.CLOSED], key=lambda x: x["deadline"], reverse=True)
    count = lambda s: sum(x["status"] == s for x in entries)
    tally = "".join(f"<li><b>{count(s)}</b><span>{s}</span></li>" for s in ed.STATUSES)
    near = [x for x in openers if (dt.date.fromisoformat(_full(x["deadline"])) - dt.date.fromisoformat(today_)).days <= 31]
    later = [x for x in openers if x not in near]
    part = lambda h, i, xs: f'<section class="x-grp" aria-labelledby="{i}"><h2 id="{i}">{h}</h2>{"".join(entry(x, ev(x), today_) for x in xs)}</section>' if xs else ""
    return f"""<div class="w pg x-pg x-svl x-svp"><div><h1>Said vs Happened</h1>
<p class="deck">The next 24 months of AI, in dated predictions by the people building and funding it. We write down what they said and by when. On the date, we check.</p>
<ul class="x-tally">{tally}</ul>
<p class="x-m">{f"Statuses as of {ed.day(today_)}." if entries else "The first predictions are being checked and will appear here."} We judge the claim, never the person.</p>
<div class="x-fil" role="group" aria-label="Show predictions"><button type="button" data-sv="all" aria-pressed="true">All {len(entries)}</button><button type="button" data-sv="open" aria-pressed="false">Still open {len(openers)}</button><button type="button" data-sv="shut" aria-pressed="false">Closed {len(shut)}</button></div>
{part("Closing within a month", "g1", near)}{part("Already closed", "g3", shut)}{part("Still running", "g2", later)}</div>
<aside class="x-rules" aria-labelledby="ru-h"><h2 id="ru-h">The rules of this page</h2><ul>
<li>Every claim has a named speaker, a date and a link to where it was said.</li><li>For an open prediction, the test is written before the deadline. An entry added after its date says so.</li>
<li>The original entry is frozen. Changes are added below it, with a date and a reason.</li><li>If a claim cannot be tested fairly, we say \u201cCannot be measured\u201d.</li></ul>
<p><a href="mailto:{EMAIL}?subject=A%20prediction%20to%20track">Suggest a prediction to track</a></p></aside></div>"""


# ---------- Standards ----------
MEANS = {"Brief": "A short summary of one event, with what it changes.",
         "Story": "One event, with two or more sources where they exist, in the full format.",
         "The Daily One": "The one story Kunal picks each day, with his take.",
         "Said vs Happened": "A dated claim, its deadline and the evidence so far.",
         "Conversation": "What was said in a long interview, and the question nobody asked next.",
         "Opinion": "Kunal\u2019s own view. Newsletter and signed pieces only."}


def standards(e, corrections, preview=False):
    rows = "".join(f'<div><dt>{chip(l)}</dt><dd><p>{MEANS[l]}</p><p class="x-m">{E(ed.how_made({"label": l, "approved": True, "approver": "k", "words_are": "quotation", "timecode_checked": True, "rules_passed": True}))}</p></dd></div>' for l in ed.LABELS)
    text = ((e.get("settings") or {}).get("disclosure_text") or {}).get("value")
    if text:
        disc = paras(text)
    elif preview:
        disc = '<p class="x-wait x-box">Kunal writes this: a short public statement of his work and his own products. Nothing has been drafted for him.</p>'
    else:
        disc = "<p>A statement of Kunal\u2019s work and his own products is being written and will appear here.</p>"
    log = "".join(f'<li><time datetime="{E(c["when"])}">{ed.day(c["when"])}, {ed.clock(c["when"])}</time><p>{f"""<a href="{E(c["url"])}">{E(c["headline"].rstrip("."))}</a>. """ if c.get("url") else ""}{E(c["what_changed"])} {E(c["why"])}</p></li>' for c in corrections)
    return f"""<div class="w pg x-pg"><h1>Standards</h1><p class="deck">What we publish, how it is made, and how we fix mistakes.</p></div>
<div class="w x-std"><nav class="x-toc" aria-label="On this page"><a href="#labels">What we publish</a><a href="#ai">How we use AI</a><a href="#src">Sources</a><a href="#corrections">Corrections</a><a href="#disclosures">Disclosures</a><a href="#contact">Tips and contact</a></nav>
<div class="pr x-pr">
<section id="labels"><h2>What we publish</h2><p>Every item carries one of six labels, and a line that says how it was made. If a person reviewed it, the line says so.</p><dl class="x-labs">{rows}</dl>
<p>We do not publish party politics, personal attacks, or medical or investment advice.</p></section>
<section id="ai"><h2>How we use AI</h2><p>AI helps find news, group reports of the same event and draft summaries from the linked sources. It does not decide what matters.</p><p>Kunal Mukherjee picks The Daily One, writes or approves his take, and approves every prediction status and correction. An opinion appears only if he wrote it.</p></section>
<section id="src"><h2>Sources</h2><p>Every item links to its original publisher. The source count is the number of different publishers, not links. Two publishers may be carrying the same agency report, and we say so in the story when we know it.</p><p>Quotes are short, exact and attributed. Summaries are shorter than the source and in our own words. A picture appears only if it shows the subject of the story.</p></section>
<section id="corrections"><h2>Corrections</h2><p>We fix errors on the page, with the date and time, and list every fix here.</p>{f'<ul class="x-fix">{log}</ul>' if log else "<p><b>No corrections so far.</b></p>"}</section>
<section id="disclosures"><h2>Disclosures</h2>{disc}<p>{"" if text else "We take no payment for coverage. Anything sponsored is labelled and kept apart from news. "}When a story touches something Kunal owns or is paid by, the story says so.</p></section>
<section id="contact"><h2>Tips and contact</h2><p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. Send a link or a document if you have one, and tell us if you do not want to be named.</p></section></div></div>"""


# ---------- Conversations ----------
def conversations(e, preview=False):
    cards = []
    for c in e.get("conversations") or []:
        cl = c["claim"]
        lst = lambda xs: "".join(f'<li>{E(x["point"])} <a href="{U(x["url"])}" target="_blank" rel="noopener">{E(x["source"])}</a></li>' for x in xs)
        waiting = [] if c.get("approved") else c.get("open_checks") or ["Words and time not checked against the audio", "Not approved by Kunal"]
        cards.append(f"""<article class="x-en x-cv"><p class="x-lab">{chip("Conversation")}<span>{E(c["show"])}</span></p>
<h2>\u201c{E(cl["exact_words"])}\u201d</h2><p class="x-by"><b>{E(cl["speaker"])}</b>, {E(c["guest_role"])}. {ed.day(c["date"])}. {("At " + E(cl["timecode"]) + ". ") if cl.get("timecode") else "No time printed in the transcript. "}<a href="{U(c["url"])}" target="_blank" rel="noopener">{E(c["episode_title"])}</a></p>
<div class="x-fa"><section><h3>Evidence for</h3><ul>{lst(c["evidence_for"])}</ul></section><section><h3>Evidence against</h3><ul>{lst(c["evidence_against"])}</ul></section></div>
<section class="x-nq"><h3>What nobody asked next</h3><p>{E(c["what_nobody_asked"])}</p></section>
{f'<p class="x-m">{E(c["interest"])}</p>' if c.get("interest") else ""}
{('<div class="x-wait x-box"><b>Still to do before this can publish</b><ul>' + "".join(f"<li>{E(w)}</li>" for w in waiting) + "</ul></div>") if waiting and preview else ""}
<p class="x-how">{E(ed.how_made({"label": "Conversation", "approved": c.get("approved"), "timecode_checked": c.get("timecode_checked")}))}</p></article>""")
    lead = '<p class="x-wait x-box">This page opens on the live site only after the ten-episode pilot, with every quote and time checked by ear. These are candidates to show the format.</p>' if preview else ""
    return f"""<div class="w pg x-pg x-svl"><div><h1>Conversations</h1><p class="deck">One claim from a long interview, the evidence for and against it, and the question nobody asked next.</p>{lead}<div class="x-cards">{"".join(cards)}</div></div><aside class="x-rules" aria-labelledby="cr-h"><h2 id="cr-h">How we choose</h2><ul><li>A podcast is a lead, not proof.</li><li>We quote a few words, with credit and a link to the episode.</li><li>If we can add nothing new, we link to the episode and do not write it up.</li></ul></aside></div>"""
