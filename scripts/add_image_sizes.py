"""Add width and height to every <img src="/images/..."> that lacks them, so the browser reserves the space
before the picture loads (no layout shift). Safe to run again. Run it after build_kai.py or build_prompts.py,
which write pages without these attributes.

    python scripts/add_image_sizes.py

Needs Pillow (pip install pillow). Images the page builds in the browser (cards) are not touched; they sit in
boxes that already have a fixed ratio.
"""
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SKIP = set()
IMG = re.compile(r"<img\b[^>]*>")
_cache = {}


def size(src):
    if src not in _cache:
        try:
            with Image.open(ROOT / src.lstrip("/").split("?")[0]) as im:
                _cache[src] = im.size
        except OSError:
            _cache[src] = None
    return _cache[src]


def fix(match):
    tag = match.group(0)
    src = re.search(r'\bsrc="(/images/[^"]+)"', tag)
    if not src or re.search(r"\bwidth=", tag):
        return tag
    dims = size(src.group(1))
    return tag.replace("<img", '<img width="%d" height="%d"' % dims, 1) if dims else tag


def main():
    changed = 0
    for path in ROOT.rglob("*.html"):
        rel = path.relative_to(ROOT).as_posix()
        if ".git/" in rel or rel in SKIP:
            continue
        text = path.read_text(encoding="utf-8")
        new = IMG.sub(fix, text)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1
    print("pages updated:", changed)


if __name__ == "__main__":
    main()
