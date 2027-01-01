#!/usr/bin/env python3
"""House-style and discoverability checks for kunalai.in."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", "node_modules", "link-check", "qc-output", "data", "newsroom", "desk"}
EM = re.compile("\u2014")
BAD_NEWSLETTER = re.compile(r"What the AI(?!!\?)")
TEXT_EXT = {".html", ".md", ".txt", ".css", ".js", ".xml"}


def iter_files():
    for path in ROOT.rglob("*"):
        if any(part in SKIP for part in path.parts):
            continue
        if path.suffix.lower() in TEXT_EXT and path.is_file():
            yield path


def visible_html(text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    return text


def main() -> int:
    problems = []
    for path in iter_files():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        sample = visible_html(text) if path.suffix == ".html" else text
        if EM.search(sample):
            problems.append(f"{rel}: em or en dash")
        if path.suffix in {".html", ".md", ".txt"} and BAD_NEWSLETTER.search(sample):
            problems.append(f"{rel}: newsletter name missing !?")
        if path.suffix == ".html" and "http-equiv=\"refresh\"" not in text and "location.replace(" not in text:
            if "<title>" not in text.lower():
                problems.append(f"{rel}: missing title")
            if 'name="description"' not in text and "name='description'" not in text:
                problems.append(f"{rel}: missing meta description")
            if "application/ld+json" not in text:
                problems.append(f"{rel}: missing JSON-LD")
            if 'property="og:title"' not in text and "property='og:title'" not in text:
                problems.append(f"{rel}: missing og:title")
            if 'class="header"' not in text:
                problems.append(f"{rel}: missing homepage header")
            if 'class="footer"' not in text:
                problems.append(f"{rel}: missing homepage footer")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    if "Kunal Mukherjee" not in llms or "What the AI!?" not in llms:
        problems.append("llms.txt: missing required names")
    sitemap = ROOT / "sitemap.xml"
    try:
        ET.parse(sitemap)
    except ET.ParseError as exc:
        problems.append(f"sitemap.xml: {exc}")
    if problems:
        print(f"House checks failed: {len(problems)}")
        for item in problems[:80]:
            print(item)
        if len(problems) > 80:
            print(f"... {len(problems) - 80} more")
        return 1
    print("House checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
