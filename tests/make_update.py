#!/usr/bin/env python3
"""Packs this branch into one update zip for the robot's own installer (see "How updates are installed" in the README).

    python3 tests/make_update.py FEED.json OUT.zip

It holds the page code, the photos and the approved edition. The robot unpacks it, builds every page from it and publishes.
Pages the robot writes itself are left out on purpose, so an upload made days later never brings back an old page.
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["README.md", "site.config.json", "daily.css", "daily.js", "v54.css", "v54.js", "data/shorts.json", "data/v54/job-score.html",
         "scripts/blueprint_pages.py", "scripts/build.py", "scripts/edition.py", "scripts/editorial.py", "scripts/key_developments.py",
         "scripts/media.py", "scripts/read_sources.py", "scripts/v54_build.py",
         "assets/fonts/OFL-libre-franklin.txt", "assets/fonts/OFL-source-serif-4.txt", "assets/fonts/libre-franklin.woff2", "assets/fonts/source-serif-4.woff2"]


def items(feed):
    return ([feed["daily_one"]] if feed.get("daily_one") else []) + (feed.get("stories") or []) + (feed.get("briefs") or [])


def main(feed_path, out):
    feed = json.loads(Path(feed_path).read_text(encoding="utf-8"))
    if feed.get("sample"):
        raise SystemExit("this is a sample feed; the live site would refuse it")
    if not feed.get("daily_one") or any(x.get("approved") is not True for x in items(feed) + (feed.get("tracker") or [])):
        raise SystemExit("something in the feed is not marked approved")
    photos = sorted({m["url"].lstrip("/") for x in items(feed) for m in x.get("media") or [] if str(m.get("url") or "").startswith("/")})
    photos += sorted({str(c[k]).lstrip("/") for c in feed.get("reels") or [] for k in ("url", "poster") if str(c.get(k) or "").startswith("/")})
    names = FILES + photos + (["media/src/CREDITS.md"] if any(p.startswith("media/src/") for p in photos) else [])
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in names:
            z.write(ROOT / n, n)
        z.write(feed_path, "data/site-feed.json")
    print(f"{out}: {len(names) + 1} files, {Path(out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
