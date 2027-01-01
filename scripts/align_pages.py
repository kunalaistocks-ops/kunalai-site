#!/usr/bin/env python3
"""Stamp the homepage header, ticker and footer onto every HTML page.

Keeps each page's title, meta, JSON-LD, main content, images, forms and scripts.
Safe to run twice. Redirect stubs are left alone.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from editorial_chrome import PERSON_LD, current_for, footer_html, header_html  # noqa: E402

SKIP_DIRS = {".git", "node_modules", "link-check", "qc-output", "desk", "data"}
HEADER_RE = re.compile(r"<header\b[\s\S]*?</header>", re.I)
FOOTER_RE = re.compile(r"<footer\b[\s\S]*?</footer>", re.I)
MAIN_RE = re.compile(r"<main\b([^>]*)>([\s\S]*?)</main>", re.I)
TICKER_OLD = '<div class="ticker">'
TICKER_NEW = '<div class="ticker" role="region" aria-label="The AI Brief">'
CARD_OLD = (
    'return `<div class="card" data-open="${c.id}" style="animation-delay:${Math.min(i,10)*40}ms" '
    'role="button" tabindex="0" aria-label="${esc(V(c.t))}">'
)
CARD_NEW = (
    'return `<article class="card" style="animation-delay:${Math.min(i,10)*40}ms">'
    '<button class="card-open" type="button" data-open="${c.id}">'
)


def is_redirect(text: str) -> bool:
    return 'http-equiv="refresh"' in text or "location.replace(" in text


def ensure_head(text: str) -> str:
    if 'href="/type.css"' not in text:
        text = text.replace("</head>", '<link rel="stylesheet" href="/type.css">\n</head>', 1)
    if 'href="/editorial.css"' not in text:
        text = text.replace("</head>", '<link rel="stylesheet" href="/editorial.css">\n</head>', 1)
    if 'href="/align.css"' not in text:
        text = text.replace("</head>", '<link rel="stylesheet" href="/align.css">\n</head>', 1)
    if 'href="/llms.txt"' not in text:
        text = text.replace(
            "</head>",
            '<link rel="alternate" type="text/plain" href="/llms.txt" title="Guide for AI assistants">\n</head>',
            1,
        )
    return text


def body_close_at(text: str) -> int:
    """Index of the document's closing body tag, ignoring the same text inside scripts."""
    return text.lower().rfind("</body>")


def insert_before_body_close(text: str, snippet: str) -> str:
    end = body_close_at(text)
    if end < 0:
        return text
    return text[:end] + snippet + text[end:]


SCRIPT_RE = re.compile(r"<script\b[^>]*>[\s\S]*?</script>", re.I)


def mask_scripts(text: str) -> tuple[str, list[str]]:
    held: list[str] = []

    def hold(match: re.Match) -> str:
        held.append(match.group(0))
        return f"<!--SCRIPT_HOLD_{len(held) - 1}-->"

    return SCRIPT_RE.sub(hold, text), held


def unmask_scripts(text: str, held: list[str]) -> str:
    for i, block in enumerate(held):
        text = text.replace(f"<!--SCRIPT_HOLD_{i}-->", block)
    return text


def page_loads(text: str, src: str) -> bool:
    return re.search(r"<script\b[^>]*\bsrc=[\"'][^\"']*" + re.escape(src), text, re.I) is not None


def ensure_scripts(text: str) -> str:
    if body_close_at(text) < 0:
        return text
    if not page_loads(text, "editorial.js"):
        text = insert_before_body_close(text, '<script src="/editorial.js" defer></script>\n')
    if not page_loads(text, "kai-analytics.js"):
        text = insert_before_body_close(text, '<script src="/kai-analytics.js" defer></script>\n')
    return text


def keep_app_mount(text: str) -> str:
    """Learn by doing renders into #app. Renaming that id to main must keep the mount."""
    if 'id="app"' in text:
        return text
    if "$('#app')" not in text and '$("#app")' not in text:
        return text
    return re.sub(
        r"(<main\b[^>]*>)",
        r'\1<div id="app"></div>',
        text,
        count=1,
        flags=re.I,
    )


def dedupe_feedback(text: str) -> str:
    """Keep one 'Was this useful?' block. A second copy repeats the same ids."""
    marker = '<section class="kr-fb"'
    first = text.find(marker)
    if first < 0:
        return text
    second = text.find(marker, first + len(marker))
    if second < 0:
        return text
    # Drop the earlier copy and the feedback script that belongs to it.
    end = text.find("</section>", first)
    if end < 0:
        return text
    end += len("</section>")
    script = '<script defer src="/kai-feedback.js'
    if text.startswith(script, end) or text[end:].lstrip().startswith(script):
        script_at = text.find(script, end)
        script_end = text.find("</script>", script_at)
        if script_at != -1 and script_end != -1 and script_at < second:
            end = script_end + len("</script>")
    return text[:first] + text[end:].lstrip("\n")


def mark_body(text: str) -> str:
    def repl(match: re.Match) -> str:
        attrs = match.group(1)
        if "aligned" in attrs:
            return match.group(0)
        if "class=" in attrs:
            attrs = re.sub(r'class="([^"]*)"', r'class="\1 aligned"', attrs, count=1)
        else:
            attrs += ' class="aligned"'
        return f"<body{attrs}>"

    return re.sub(r"<body([^>]*)>", repl, text, count=1, flags=re.I)


def fix_ticker(text: str) -> str:
    if TICKER_NEW in text:
        return text
    return text.replace(TICKER_OLD, TICKER_NEW)


def fix_nested_cards(text: str) -> str:
    if CARD_OLD not in text:
        return text
    text = text.replace(CARD_OLD, CARD_NEW)
    text = text.replace(
        '<button class="heart ${saved.has(c.id)?"on":""}" data-save="${c.id}" aria-label="Save">${HEART}</button>\n'
        '   <div class="ct">${esc(V(c.t))}</div><div class="cs">${esc(c.s)}</div></div>`;',
        '<div class="ct">${esc(V(c.t))}</div><div class="cs">${esc(c.s)}</div></button>\n'
        '   <button class="heart ${saved.has(c.id)?"on":""}" type="button" data-save="${c.id}" aria-label="Save">${HEART}</button></article>`;',
    )
    text = text.replace('.card[data-open="${c.id}"]', '[data-open="${c.id}"]')
    return text


def ensure_jsonld(text: str) -> str:
    if "application/ld+json" in text:
        return text
    block = '<script type="application/ld+json">' + json.dumps(PERSON_LD, ensure_ascii=False) + "</script>\n"
    return text.replace("</head>", block + "</head>", 1)


def fold_after_main(text: str) -> str:
    match = re.search(r"</main>([\s\S]*?)<footer\b", text, re.I)
    if not match:
        return text
    extra = match.group(1).strip()
    if not extra:
        return text
    return text[: match.start()] + extra + "</main>" + text[match.end() - len("<footer") :]


def ensure_h1(text: str) -> str:
    if re.search(r"<h1\b", text, re.I):
        return text
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    label = re.sub(r"\s+", " ", title.group(1)).strip() if title else "kunalai.in"
    label = label.split("|")[0].strip() or "kunalai.in"
    match = re.search(r"<main\b[^>]*>", text, re.I)
    if not match:
        return text
    return text[: match.end()] + f'<h1 class="vh">{label}</h1>' + text[match.end() :]


def already_editorial(text: str) -> bool:
    return 'class="header"' in text and 'class="logo"' in text and 'class="footer"' in text


def restamp(text: str, rel: str) -> str:
    current = current_for(rel)
    chrome_header = header_html(current)
    chrome_footer = footer_html()
    if HEADER_RE.search(text):
        text = HEADER_RE.sub(chrome_header, text, count=1)
    else:
        text = re.sub(r"<body([^>]*)>", lambda m: m.group(0) + chrome_header, text, count=1, flags=re.I)
    # Drop leftover v54 / kai headers that were not the first header.
    text = re.sub(r'<header class="(?:mh|kn-header|site|top)"[\s\S]*?</header>', "", text)
    if FOOTER_RE.search(text):
        text = FOOTER_RE.sub(chrome_footer, text, count=1)
    else:
        text = insert_before_body_close(text, chrome_footer)
    text = re.sub(r'<footer class="(?:kn-footer|site|ft)"[\s\S]*?</footer>', "", text)
    main = MAIN_RE.search(text)
    if main:
        attrs = main.group(1)
        inner = main.group(2)
        if 'id="' not in attrs:
            attrs += ' id="app"'
        if "wrap" not in attrs:
            if "class=" in attrs:
                attrs = re.sub(r'class="([^"]*)"', r'class="\1 wrap site-main"', attrs, count=1)
            else:
                attrs += ' class="wrap site-main"'
        elif "site-main" not in attrs:
            attrs = re.sub(r'class="([^"]*)"', r'class="\1 site-main"', attrs, count=1)
        text = text[: main.start()] + f"<main{attrs}>{inner}</main>" + text[main.end() :]
    text = re.sub(r'<a class="skip" href="#main">Skip to content</a>\s*', "", text)
    text = mark_body(text)
    text = ensure_head(text)
    text = fix_ticker(text)
    if "<main" in text and 'id="main"' not in text.split("<main", 1)[1][:180]:
        text = re.sub(r"<main\b([^>]*)\sid=\"app\"", r'<main\1 id="main"', text, count=1, flags=re.I)
        if 'id="main"' not in text.split("<main", 1)[1][:180]:
            text = text.replace("<main", '<main id="main"', 1)
    text = fold_after_main(text)
    text = ensure_h1(text)
    return text


def align_html(text: str, rel: str) -> str:
    if is_redirect(text):
        return text
    # Card and prompt templates live inside scripts, so those string fixes run first.
    text = fix_nested_cards(text)
    text = text.replace(
        '<button class="card-open" type="button" data-open="${c.id}" aria-label="${esc(V(c.t))}">',
        '<button class="card-open" type="button" data-open="${c.id}">',
    )
    text = text.replace(
        '`<div class="mk">${esc(c.s)}</div><h3>${esc(V(c.t))}</h3>',
        '`<div class="mk">${esc(c.s)}</div><h1>${esc(V(c.t))}</h1>',
    )
    text, held = mask_scripts(text)
    text = _align_masked(text, rel)
    text = unmask_scripts(text, held)
    text = ensure_scripts(text)
    text = ensure_jsonld(text)
    return keep_app_mount(text)


def _align_masked(text: str, rel: str) -> str:
    text = dedupe_feedback(text)
    text = text.replace('<dialog id="menu"', '<dialog id="menuDialog"')
    text = text.replace('class="filterrow" aria-label=', 'class="filterrow" role="group" aria-label=')
    if already_editorial(text):
        text = fix_ticker(text)
        text = ensure_head(text)
        text = text.replace('aria-label="Kunal AI home"', 'aria-label="kunalai.in home"')
        text = re.sub(
            r'<a class="skip" href="#main">Skip to content</a>(<header class="header">)',
            r'\1<a class="skip" href="#main">Skip to content</a>',
            text,
            count=1,
        )
        text = text.replace('<h3>Explore</h3>', '<p class="fh">Explore</p>').replace('<h3>Connect</h3>', '<p class="fh">Connect</p>')
        if "<main" in text and 'id="main"' not in text.split("<main", 1)[1][:180]:
            text = re.sub(r"<main\b([^>]*)\sid=\"app\"", r'<main\1 id="main"', text, count=1, flags=re.I)
            if 'id="main"' not in text.split("<main", 1)[1][:180]:
                text = text.replace("<main", '<main id="main"', 1)
        text = text.replace('href="#app"', 'href="#main"')
        text = fold_after_main(text)
        text = ensure_h1(text)
        return text
    return restamp(text, rel)


def iter_pages():
    for path in sorted(ROOT.rglob("*.html")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def main() -> int:
    changed = 0
    for path in iter_pages():
        rel = path.relative_to(ROOT).as_posix()
        original = path.read_text(encoding="utf-8")
        updated = align_html(original, rel)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"aligned {changed} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
