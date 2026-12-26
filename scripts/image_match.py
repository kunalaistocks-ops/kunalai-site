#!/usr/bin/env python3
"""Match each daily story to a free, license-safe, topic-relevant photo."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "kunalai.in/1.0 (https://kunalai.in; daily news image matcher)"
CACHE = ROOT / "data" / "image_cache.json"
FALLBACK_DIR = ROOT / "assets" / "fallbacks"
DAILY_DIR = ROOT / "assets" / "daily"

TOPIC_RULES = [
    (("humanoid", "robot", "robotics"), "humanoid robot", "robot"),
    (("chip", "semiconductor", "nvidia", "gpu", "memory", "qualcomm", "intel"), "semiconductor chip", "chip"),
    (("phone", "smartphone", "iphone", "android", "pixel"), "person using smartphone", "phone"),
    (("mumbai", "delhi", "bengaluru", "bangalore", "india"), "mumbai city street", "india"),
    (("school", "classroom", "student", "teacher", "education"), "classroom students", "classroom"),
    (("hospital", "health", "doctor", "clinic", "medical"), "hospital corridor", "hospital"),
    (("bank", "finance", "ipo", "invest", "rupee", "stock", "fraud"), "stock market finance", "finance"),
    (("factory", "manufactur", "plant", "industrial"), "factory automation", "factory"),
    (("job", "hiring", "career", "office", "employee", "worker", "layoff"), "office workers meeting", "careers"),
    (("child", "family", "parent", "teen", "toy"), "family home", "family"),
    (("startup", "company", "business", "market", "brand"), "modern office building", "business"),
]


def _load(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def _save(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def topic_query(title, category=""):
    blob = f"{title} {category}".lower()
    for words, query, key in TOPIC_RULES:
        if any(w in blob for w in words):
            return query, key
    return "artificial intelligence technology", "business"


def _get(url, timeout=18, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        ctype = r.headers.get("Content-Type", "")
        status = getattr(r, "status", 200)
    return status, ctype, data if binary else data.decode("utf-8", "ignore")


def _ok_photo(width, mime, url):
    mime = (mime or "").lower()
    url = (url or "").lower()
    if width and width < 800:
        return False
    if "svg" in mime or url.endswith(".svg") or "logo" in url:
        return False
    return bool(url)


def search_openverse(query):
    params = urllib.parse.urlencode({
        "q": query,
        "license_type": "commercial,modification",
        "page_size": "12",
    })
    url = "https://api.openverse.org/v1/images/?" + params
    try:
        data = None
        last_err = None
        for attempt in range(4):
            try:
                status, _, body = _get(url)
                if status != 200:
                    last_err = f"status {status}"
                    time.sleep(1.5 * (attempt + 1))
                    continue
                data = json.loads(body)
                break
            except Exception as e:
                last_err = e
                time.sleep(1.8 * (attempt + 1))
        if data is None:
            print(f"openverse failed for {query}: {last_err}")
            return []
    except Exception as e:
        print(f"openverse failed for {query}: {e}")
        return []
    out = []
    for item in data.get("results") or []:
        href = item.get("url") or ""
        width = item.get("width") or 0
        if not _ok_photo(width, item.get("filetype") or "", href):
            continue
        out.append({
            "url": href,
            "width": width,
            "height": item.get("height") or 0,
            "creator": item.get("creator") or "",
            "license": item.get("license") or "",
            "license_url": item.get("license_url") or "",
            "landing": item.get("foreign_landing_url") or href,
            "title": item.get("title") or query,
            "provider": item.get("provider") or "openverse",
            "source": "openverse",
        })
    return out


def search_wikimedia(query):
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": "6",
        "gsrlimit": "10",
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "format": "json",
    })
    url = "https://commons.wikimedia.org/w/api.php?" + params
    data = None
    for attempt in range(3):
        try:
            _, _, body = _get(url)
            data = json.loads(body)
            if data.get("error", {}).get("code") == "cirrussearch-too-busy-error":
                time.sleep(1.2 * (attempt + 1))
                continue
            break
        except Exception as e:
            print(f"wikimedia failed for {query}: {e}")
            time.sleep(1.0 * (attempt + 1))
    if not data or data.get("error"):
        # fallback to list=search, then imageinfo
        try:
            params = urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srnamespace": "6",
                "srlimit": "8",
                "format": "json",
            })
            _, _, body = _get("https://commons.wikimedia.org/w/api.php?" + params)
            hits = json.loads(body).get("query", {}).get("search") or []
            titles = "|".join(h["title"] for h in hits if h.get("title"))
            if not titles:
                return []
            params = urllib.parse.urlencode({
                "action": "query",
                "titles": titles,
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "format": "json",
            })
            _, _, body = _get("https://commons.wikimedia.org/w/api.php?" + params)
            data = json.loads(body)
        except Exception as e:
            print(f"wikimedia fallback failed for {query}: {e}")
            return []
    out = []
    for page in ((data.get("query") or {}).get("pages") or {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        href = info.get("url") or ""
        width = info.get("width") or 0
        if not _ok_photo(width, info.get("mime") or "", href):
            continue
        meta = info.get("extmetadata") or {}
        title = (page.get("title") or "").replace("File:", "")
        thumb = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(title) + "?width=1400"
        out.append({
            "url": thumb,
            "width": width,
            "height": info.get("height") or 0,
            "creator": re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value") or ""),
            "license": (meta.get("LicenseShortName") or {}).get("value") or "",
            "license_url": (meta.get("LicenseUrl") or {}).get("value") or "",
            "landing": info.get("descriptionurl") or href,
            "title": title,
            "provider": "wikimedia",
            "source": "wikimedia",
        })
    return out


def search_unsplash(query):
    key = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": query, "per_page": "8", "orientation": "landscape"})
    url = "https://api.unsplash.com/search/photos?" + params
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Authorization": f"Client-ID {key}"})
        with urllib.request.urlopen(req, timeout=18) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"unsplash failed for {query}: {e}")
        return []
    out = []
    for item in data.get("results") or []:
        href = ((item.get("urls") or {}).get("regular") or "")
        width = item.get("width") or 0
        if not _ok_photo(width, "image/jpeg", href):
            continue
        user = item.get("user") or {}
        out.append({
            "url": href,
            "width": width,
            "height": item.get("height") or 0,
            "creator": user.get("name") or "",
            "license": "Unsplash License",
            "license_url": "https://unsplash.com/license",
            "landing": (item.get("links") or {}).get("html") or href,
            "title": item.get("alt_description") or query,
            "provider": "unsplash",
            "source": "unsplash",
        })
    return out


def search_pexels(query):
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": query, "per_page": "8", "orientation": "landscape"})
    url = "https://api.pexels.com/v1/search?" + params
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Authorization": key})
        with urllib.request.urlopen(req, timeout=18) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"pexels failed for {query}: {e}")
        return []
    out = []
    for item in data.get("photos") or []:
        href = ((item.get("src") or {}).get("large") or "")
        width = item.get("width") or 0
        if not _ok_photo(width, "image/jpeg", href):
            continue
        out.append({
            "url": href,
            "width": width,
            "height": item.get("height") or 0,
            "creator": item.get("photographer") or "",
            "license": "Pexels License",
            "license_url": "https://www.pexels.com/license/",
            "landing": item.get("url") or href,
            "title": item.get("alt") or query,
            "provider": "pexels",
            "source": "pexels",
        })
    return out


def download_image(url, dest: Path):
    try:
        status, ctype, blob = _get(url, timeout=25, binary=True)
    except Exception as e:
        print(f"image download failed: {url[:80]} ({e})")
        return False
    if status != 200 or len(blob) < 8000 or "svg" in (ctype or "").lower():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(blob)
    return True


def fallback_for(key, used):
    index = _load(FALLBACK_DIR / "index.json", {})
    order = [key, "business", "careers", "family", "money", "india", "chip", "robot", "phone", "classroom", "hospital", "finance", "factory"]
    for name in order:
        path = FALLBACK_DIR / f"{name}.jpg"
        rel = f"/assets/fallbacks/{name}.jpg"
        if path.exists() and rel not in used:
            meta = index.get(name) or {}
            return {
                "image": rel,
                "image_remote": meta.get("source_url") or rel,
                "image_alt": meta.get("title") or name,
                "image_credit": meta.get("creator") or "kunalai.in",
                "image_license": meta.get("license") or "fallback",
                "image_source": meta.get("provider") or "fallback",
                "image_landing": meta.get("foreign_landing_url") or rel,
                "image_query": name,
            }
    # last resort: existing discovery stills
    for i in range(1, 8):
        rel = f"/assets/discovery/img-0{i}.jpg"
        if rel not in used and (ROOT / rel.lstrip("/")).exists():
            return {
                "image": rel,
                "image_remote": rel,
                "image_alt": "Editorial photograph",
                "image_credit": "kunalai.in",
                "image_license": "site archive",
                "image_source": "fallback",
                "image_landing": rel,
                "image_query": key,
            }
    return None


def match_story(story, used, date_stamp):
    query, key = topic_query(story.get("title") or "", story.get("category") or "")
    cache = _load(CACHE, {})
    candidates = []
    for finder in (search_openverse, search_wikimedia, search_unsplash, search_pexels):
        found = finder(query)
        candidates.extend(found)
        if len(candidates) >= 4:
            break
        time.sleep(0.25)
    slug = story.get("slug") or hashlib.sha1((story.get("title") or "story").encode()).hexdigest()[:12]
    dest = DAILY_DIR / f"{date_stamp}-{slug}.jpg"
    rel = f"/assets/daily/{dest.name}"
    for cand in candidates:
        ident = cand["url"]
        if ident in used or cand.get("landing") in used:
            continue
        if dest.exists() or download_image(cand["url"], dest):
            used.add(ident)
            used.add(cand.get("landing") or ident)
            used.add(rel)
            result = {
                "image": rel,
                "image_remote": cand["url"],
                "image_alt": cand.get("title") or query,
                "image_credit": cand.get("creator") or cand.get("provider") or "",
                "image_license": cand.get("license") or "",
                "image_source": cand.get("source") or "",
                "image_landing": cand.get("landing") or cand["url"],
                "image_query": query,
            }
            cache[slug] = result
            _save(CACHE, cache)
            return result
    fb = fallback_for(key, used)
    if fb:
        used.add(fb["image"])
        cache[slug] = fb
        _save(CACHE, cache)
        return fb
    return {
        "image": "/assets/discovery/img-01.jpg",
        "image_remote": "/assets/discovery/img-01.jpg",
        "image_alt": query,
        "image_credit": "kunalai.in",
        "image_license": "site archive",
        "image_source": "fallback",
        "image_landing": "/assets/discovery/img-01.jpg",
        "image_query": query,
    }


def attach_images(stories, today):
    used = set()
    stamp = today.isoformat() if hasattr(today, "isoformat") else str(today)
    DAILY_DIR.mkdir(parents=True, exist_ok=True)
    for story in stories:
        meta = match_story(story, used, stamp)
        story.update(meta)
        print(f"image {story.get('slug')}: {meta['image']} ({meta['image_source']}, {meta['image_query']})")
    # persist into daily.json without dropping existing keys
    bank_path = ROOT / "data" / "daily.json"
    bank = _load(bank_path, {})
    bank["edition_images"] = {
        "date": stamp,
        "stories": [
            {
                "slug": s.get("slug"),
                "title": s.get("title"),
                "image": s.get("image"),
                "image_remote": s.get("image_remote"),
                "image_credit": s.get("image_credit"),
                "image_license": s.get("image_license"),
                "image_source": s.get("image_source"),
                "image_landing": s.get("image_landing"),
                "image_query": s.get("image_query"),
            }
            for s in stories
        ],
    }
    _save(bank_path, bank)
    return stories
