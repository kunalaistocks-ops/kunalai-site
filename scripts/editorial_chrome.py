#!/usr/bin/env python3
"""Homepage chrome shared by every kunalai.in page.

The 31 Dec 2026 AI Brief header, ticker and footer are the source of truth.
"""
from __future__ import annotations

import html
import json

E = html.escape
SITE = "https://kunalai.in"
BRIEF = "Understand the change. Decide what to do with it."
FUNCTIONAL = (
    "Independent, human-led AI journalism and practical ideas for people, brands and businesses. "
    "By Kunal Mukherjee, Mumbai."
)
BIO = (
    "Kunal Mukherjee is a Human + AI strategist and business builder in Mumbai, India. "
    "Built brands and businesses at Disney, UTV and Zoom TV. He writes the weekly newsletter "
    "What the AI!? on practical AI for non-technical managers, and created The Human Line by Kunal Mukherjee."
)
NAV = [
    ("Today in AI", "/today/", "today"),
    ("Work & money", "/work-money/", "work-money"),
    ("Brands & business", "/brands-business/", "brands-business"),
    ("Life & trust", "/life-trust/", "life-trust"),
    ("Tools", "/tools/", "tools"),
]
SEARCH_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg>'
)
MENU_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 6h18M3 12h18M3 18h18"/></svg>'
)
ARROW = '<span class="arrow" aria-hidden="true">→</span>'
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


def current_for(rel: str) -> str:
    rel = (rel or "").replace("\\", "/")
    if rel in ("index.html", ""):
        return "home"
    if rel.startswith("today"):
        return "today"
    if rel.startswith("work-money"):
        return "work-money"
    if rel.startswith("brands-business"):
        return "brands-business"
    if rel.startswith("life-trust"):
        return "life-trust"
    if rel.startswith(("tools", "learn", "built", "brain-gym", "explore", "prompt", "kai/", "collection", "favourites")):
        return "tools"
    return ""


def header_html(current: str = "") -> str:
    nav = []
    for label, href, key in NAV:
        cur = ' aria-current="page"' if key == current else ""
        nav.append(f'<a href="{href}"{cur}>{E(label)}</a>')
    return (
        '<header class="header"><a class="skip" href="#main">Skip to content</a><div class="wrap">'
        '<a href="/" class="logo" aria-label="kunalai.in home">kunalai<span>.</span>in</a>'
        f'<nav class="nav" aria-label="Main navigation">{"".join(nav)}</nav>'
        '<div class="right">'
        f'<a class="iconbtn" href="/search/" aria-label="Search">{SEARCH_SVG}</a>'
        '<a href="/newsletter/" class="cta">Subscribe</a>'
        f'<button class="iconbtn mobile" id="menuBtn" aria-label="Open menu" aria-expanded="false">{MENU_SVG}</button>'
        "</div></div>"
        '<nav id="menu" class="menu" aria-label="Mobile navigation">'
        '<a href="/today/">Today in AI</a><a href="/work-money/">Work &amp; money</a>'
        '<a href="/brands-business/">Brands &amp; business</a><a href="/life-trust/">Life &amp; trust</a>'
        '<a href="/tools/">Tools &amp; learning</a><a href="/human-line/">The Human Line</a>'
        '<a href="/about/">About Kunal</a></nav></header>'
        '<div class="ticker" role="region" aria-label="The AI Brief"><div class="wrap">'
        '<span class="dot"></span><b>THE AI BRIEF</b>'
        f"<span>{E(BRIEF)}</span>"
        f'<a class="link" href="/today/" style="margin-left:auto">Latest edition {ARROW}</a>'
        "</div></div>"
    )


def footer_html() -> str:
    return (
        '<footer class="footer"><div class="wrap"><div>'
        '<a class="logo" href="/">kunalai<span>.</span>in</a>'
        f"<p>{E(FUNCTIONAL)}</p></div><div><p class=\"fh\">Explore</p>"
        '<a href="/today/">Today\'s edition</a><a href="/newsletter/">WHAT THE AI!?</a>'
        '<a href="/tools/">Free tools &amp; learning</a><a href="/human-line/">The Human Line</a></div>'
        "<div><p class=\"fh\">Connect</p><a href=\"/about/\">About Kunal</a>"
        '<a href="https://www.linkedin.com/in/kunal--mukherjee/" target="_blank" rel="noopener">LinkedIn ↗</a>'
        '<a href="https://www.instagram.com/whattheai2027/" target="_blank" rel="noopener">Instagram ↗</a>'
        '<a href="https://www.youtube.com/@whattheai2027" target="_blank" rel="noopener">YouTube ↗</a>'
        "</div></div></footer>"
    )


def document(
    title: str,
    description: str,
    canonical: str,
    body: str,
    current: str = "",
    extra_head: str = "",
    extra_script: str = "",
    og_type: str = "website",
    og_image: str = "",
    robots: str = "index, follow, max-image-preview:large",
    json_ld: str = "",
    body_class: str = "",
    main_class: str = "wrap",
) -> str:
    if json_ld.strip().startswith("<script"):
        ld_block = json_ld
    else:
        ld = json_ld or json.dumps(PERSON_LD, ensure_ascii=False)
        ld_block = f'<script type="application/ld+json">{ld}</script>'
    image = og_image or f"{SITE}/og-image.png"
    cls = f' class="{E(body_class)}"' if body_class else ""
    return f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{E(canonical)}">
<meta name="author" content="Kunal Mukherjee">
<meta name="robots" content="{E(robots)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{E(canonical)}">
<meta property="og:image" content="{E(image)}">
<meta property="og:type" content="{E(og_type)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(description)}">
<meta name="twitter:image" content="{E(image)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="kunalai.in stories" href="/stories.xml">
<link rel="alternate" type="application/rss+xml" title="What the AI!?" href="/feed.xml">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">
<link rel="stylesheet" href="/type.css">
{extra_head}
<link rel="stylesheet" href="/editorial.css">
<link rel="stylesheet" href="/align.css">
{ld_block}
</head>
<body{cls}>
{header_html(current)}
<main id="main" class="{E(main_class)}">
{body}
</main>
{footer_html()}
<script src="/editorial.js" defer></script>
<script src="/kai-analytics.js" defer></script>
{extra_script}
</body>
</html>
"""
