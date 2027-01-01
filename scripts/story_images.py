#!/usr/bin/env python3
"""Attach one verified, topic-matched, licensed photo to each published story.

The daily editorial build calls this before it writes Today, the homepage and
story pages, so the next newsroom run keeps the same pictures.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import image_match
import media

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "story_images.json"


def plain(text):
    text = re.sub(r"<[^>]+>", "", str(text or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def licence_name(raw, license_url=""):
    """Map a source licence onto the names media.py will publish."""
    value = plain(raw)
    low = value.lower().replace("_", " ")
    url = str(license_url or "").lower()
    version = ""
    found = re.search(r"([1-4]\.\d)", value + " " + url)
    if found:
        version = found.group(1)
    if "by-sa" in low or "by sa" in low or low == "by-sa":
        name = f"CC BY-SA {version}".strip()
    elif low in {"by", "cc by", "cc-by", "cc by 2.0", "cc by 3.0", "cc by 4.0"} or low.startswith("cc by "):
        name = f"CC BY {version}".strip() if version else "CC BY"
    elif low in {"cc0", "cc0 1.0", "cc-zero"}:
        name = "CC0"
    elif "public domain" in low or low in {"pdm", "pd"}:
        name = "Public domain"
    elif "unsplash" in low:
        name = "Unsplash licence"
    elif "pexels" in low:
        name = "Pexels licence"
    elif "godl" in low:
        name = "GODL-India"
    else:
        name = value
    return name if media.LICENCES.fullmatch(name) else ""


def source_url(meta):
    for key in ("image_landing", "image_remote", "license_url"):
        url = str(meta.get(key) or "")
        if url.startswith("https://"):
            return url
    return ""


def media_item(story, meta):
    licence = licence_name(meta.get("image_license"), meta.get("license_url"))
    credit = plain(meta.get("image_credit")) or plain(meta.get("image_source"))
    landing = source_url(meta)
    local = str(meta.get("image") or "")
    if not licence or not credit or not landing or not local.startswith("/"):
        return None
    if not image_match.http_ok(local):
        return None
    return {
        "type": "image",
        "url": local,
        "alt": story.get("headline") or plain(meta.get("image_alt")) or "Story photograph",
        "caption": plain(meta.get("image_alt")) or story.get("headline") or "",
        "credit": credit,
        "licence": licence,
        "source_url": landing,
        "query": meta.get("image_query") or "",
    }


def load_cache():
    try:
        data = json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def save_cache(cache):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def attach_story_images(stories):
    """Give every story a unique licensed photo, then cut the card sizes."""
    cache = load_cache()
    used = set()
    taken = set()
    match_rows = []
    for story in stories:
        slug = story.get("canonical_slug") or story.get("id") or "story"
        cached = cache.get(slug) if isinstance(cache.get(slug), dict) else None
        item = None
        if cached and cached.get("url") not in used and media_item(story, {
            "image": cached.get("url"),
            "image_license": cached.get("licence"),
            "image_credit": cached.get("credit"),
            "image_landing": cached.get("source_url"),
            "image_remote": cached.get("source_url"),
            "image_alt": cached.get("caption"),
            "image_query": cached.get("query"),
        }):
            item = media_item(story, {
                "image": cached.get("url"),
                "image_license": cached.get("licence"),
                "image_credit": cached.get("credit"),
                "image_landing": cached.get("source_url"),
                "image_alt": cached.get("caption"),
                "image_query": cached.get("query"),
            })
        if not item:
            match_rows.append(story)
            continue
        taken.add(item["url"])
        used.add(item["url"])
        story["media"] = [item]
        media.prepare(story)
        if not story.get("media"):
            match_rows.append(story)
            taken.discard(item["url"])

    for story in match_rows:
        slug = story.get("canonical_slug") or story.get("id") or "story"
        item = None
        for _attempt in range(6):
            meta = image_match.match_story(
                {"slug": slug, "title": story.get("headline") or "", "category": story.get("beat") or ""},
                used,
                "story",
            )
            item = media_item(story, meta)
            if item and item["url"] not in taken:
                break
            used.add(meta.get("image") or meta.get("image_remote") or slug)
            item = None
        if not item:
            raise RuntimeError(f"no licensed unique photo for {slug}")
        story["media"] = [item]
        media.prepare(story)
        if not story.get("media") or not story["media"][0].get("files"):
            raise RuntimeError(f"photo failed verification for {slug}")
        taken.add(item["url"])
        used.add(item["url"])
        cache[slug] = {
            "url": item["url"],
            "credit": item["credit"],
            "licence": item["licence"],
            "source_url": item["source_url"],
            "caption": item["caption"],
            "query": item.get("query") or "",
        }

    urls = []
    for story in stories:
        photo = media.first_photo(story)
        if not photo or not photo.get("files"):
            raise RuntimeError(f"story has no verified photo: {story.get('canonical_slug')}")
        urls.append(photo["url"])
        cache[story.get("canonical_slug")] = {
            "url": photo["url"],
            "credit": photo["credit"],
            "licence": photo["licence"],
            "source_url": photo["source_url"],
            "caption": photo.get("caption") or "",
            "query": photo.get("query") or "",
        }
    if len(set(urls)) != len(urls):
        raise RuntimeError("two stories share a photo")
    save_cache(cache)
    print(f"story images: {len(stories)} verified photos")
    return stories
