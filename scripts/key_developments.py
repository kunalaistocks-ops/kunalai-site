#!/usr/bin/env python3
"""Collect official lab updates for the daily Key Developments tabs."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
UA = "kunalai.in/1.0 (https://kunalai.in; daily key developments)"
BROWSER_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124 Safari/537.36"
)

TABS = [
    ("openai", "OpenAI / ChatGPT"),
    ("anthropic", "Anthropic / Claude"),
    ("google", "Google / Gemini"),
    ("frontier", "xAI, Meta & Frontier Labs"),
]

# Candidate feeds. Dead URLs are dropped at build time after a live check.
TAB_FEEDS = {
    "openai": [
        {"name": "OpenAI News", "url": "https://openai.com/news/rss.xml", "lab": "OpenAI"},
        {"name": "OpenAI Blog", "url": "https://openai.com/blog/rss.xml", "lab": "OpenAI"},
    ],
    "anthropic": [
        {
            "name": "Anthropic News",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/anthropic-news.xml",
            "lab": "Anthropic",
        },
        {
            "name": "Claude News",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/claude-news.xml",
            "lab": "Claude",
        },
        {
            "name": "Anthropic Research",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/anthropic-research.xml",
            "lab": "Anthropic",
        },
        {
            "name": "Claude Blog",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/claude-blog.xml",
            "lab": "Claude",
        },
    ],
    "google": [
        {"name": "Google AI Blog", "url": "https://blog.google/technology/ai/rss/", "lab": "Google AI"},
        {"name": "Google DeepMind", "url": "https://deepmind.google/blog/rss.xml", "lab": "Google DeepMind"},
        {
            "name": "Google DeepMind on Google Blog",
            "url": "https://blog.google/technology/google-deepmind/rss/",
            "lab": "Google DeepMind",
        },
    ],
    "frontier": [
        {"name": "Grok News", "url": "https://grok.com/news", "lab": "SpaceXSI", "kind": "grok-news"},
        {"name": "Meta AI", "url": "https://about.fb.com/news/tag/ai/feed/", "lab": "Meta"},
        {"name": "NVIDIA Blog", "url": "https://blogs.nvidia.com/feed/", "lab": "NVIDIA"},
        {
            "name": "NVIDIA Generative AI",
            "url": "https://blogs.nvidia.com/blog/category/generative-ai/feed/",
            "lab": "NVIDIA",
        },
        {"name": "Mistral News", "url": "https://mistral.ai/news/rss", "lab": "Mistral"},
        {
            "name": "Mistral News mirror",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/mistral-news.xml",
            "lab": "Mistral",
        },
        {
            "name": "Perplexity changelog",
            "url": "https://docs.perplexity.ai/docs/resources/changelog/rss.xml",
            "lab": "Perplexity",
            "kind": "perplexity-changelog",
        },
        {
            "name": "SpaceXSI news mirror",
            "url": "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/spacex-ai-news.xml",
            "lab": "SpaceXSI",
        },
    ],
}

# Replacement candidates if a primary URL dies.
FEED_FALLBACKS = {
    "https://openai.com/news/rss.xml": [
        "https://openai.com/blog/rss.xml",
        "https://news.google.com/rss/search?q=site:openai.com+when:21d&hl=en-US&gl=US&ceid=US:en",
    ],
    "https://blog.google/technology/ai/rss/": [
        "https://blog.google/rss/",
        "https://news.google.com/rss/search?q=site:blog.google+Gemini+when:21d&hl=en-US&gl=US&ceid=US:en",
    ],
    "https://deepmind.google/blog/rss.xml": [
        "https://blog.google/technology/google-deepmind/rss/",
        "https://blog.google/innovation-and-ai/models-and-research/google-deepmind/rss/",
    ],
    "https://mistral.ai/news/rss": [
        "https://mistral.ai/rss.xml",
        "https://raw.githubusercontent.com/alan-turing-institute/ai-rss-feeds/main/feeds/mistral-news.xml",
    ],
    "https://grok.com/news": [
        "https://spacexsi.com/news",
        "https://x.ai/news",
    ],
}


def _now():
    return dt.datetime.now(IST)


def _clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = text.replace("\u2014", ", ").replace("\u2013", " to ")
    return re.sub(r"\s+", " ", text).strip()


def _http_get(url, timeout=18, ua=None):
    req = urllib.request.Request(url, headers={"User-Agent": ua or UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return getattr(r, "status", 200), r.getheader("Content-Type", ""), r.read(), r.geturl()


def _parse_when(entry, fallback=None):
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    if t:
        try:
            return dt.datetime(*t[:6], tzinfo=dt.timezone.utc).astimezone(IST)
        except Exception:
            pass
    return fallback or _now()


def _nice_day(when):
    if hasattr(when, "day"):
        return f"{when.day} {when.strftime('%B %Y')}"
    return str(when or "")


def _summary_from(text, title, lab):
    text = _clean(text)
    if text.lower().startswith(title.lower()):
        text = text[len(title) :].strip(" -:.")
    if len(text) > 220:
        cut = text[:217].rsplit(" ", 1)[0]
        text = (cut or text[:217]).rstrip(".,;:") + "."
    if len(text) < 40:
        text = f"{lab} published this official update: {title}."
    captiony = text.lower()
    if any(captiony.startswith(p) for p in ("portrait of", "collage of", "animated ", "two people", "scrolling collage")):
        text = f"{lab} published this official update: {title}."
    return text


def _item(title, link, summary, when, lab, source):
    title = _clean(title)
    link = (link or "").strip()
    if not title or not link:
        return None
    if link.startswith("/") or "news.google.com/" in link:
        return None
    if title.lower() in {lab.lower(), "perplexity ai", "openai", "google"}:
        return None
    if len(title) > 110:
        title = title[:107].rsplit(" ", 1)[0].rstrip(".,;:")
    return {
        "title": title[:140],
        "summary": _summary_from(summary, title, lab),
        "link": link,
        "lab": lab,
        "source": source,
        "when": when.isoformat() if hasattr(when, "isoformat") else str(when),
        "date_label": _nice_day(when),
        "sort": when.timestamp() if hasattr(when, "timestamp") else 0,
    }


def _resolve_google_news(link):
    if "news.google.com/" not in link:
        return link
    try:
        from build import publisher_url
    except Exception:
        try:
            import sys
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from build import publisher_url
        except Exception:
            return link
    resolved = publisher_url(link)
    return resolved or link


def _feedparser():
    try:
        import feedparser
        return feedparser
    except ImportError:
        return None


def probe_feed(url):
    """Return (ok, status, entries, final_url, error)."""
    try:
        status, ctype, body, final = _http_get(url, timeout=18)
    except urllib.error.HTTPError as e:
        return False, e.code, [], url, str(e)
    except Exception as e:
        return False, 0, [], url, str(e)
    if status != 200:
        return False, status, [], final, f"HTTP {status}"
    head = body[:200].lstrip().lower()
    looks_feed = (
        b"<rss" in body[:800].lower()
        or b"<feed" in body[:800].lower()
        or b"<rdf:rdf" in body[:800].lower()
        or "xml" in (ctype or "").lower()
        or url.endswith(".xml")
        or "rss" in url
    )
    if looks_feed or head.startswith(b"<?xml") or b"<rss" in head or b"<feed" in head:
        fp = _feedparser()
        if not fp:
            return False, status, [], final, "feedparser missing"
        parsed = fp.parse(body)
        entries = list(parsed.entries or [])
        if not entries:
            return False, status, [], final, "no entries"
        return True, status, entries, final, ""
    # HTML pages are handled by dedicated scrapers.
    if b"<html" in body[:400].lower():
        return True, status, [], final, "html"
    return False, status, [], final, f"unrecognised content-type {ctype}"


def _entries_from_rss(feed, entries):
    out = []
    kind = feed.get("kind") or "rss"
    lab = feed.get("lab") or feed.get("name")
    for en in entries:
        title = _clean(en.get("title", ""))
        link = en.get("link") or ""
        summary = en.get("summary") or en.get("description") or ""
        if kind == "perplexity-changelog":
            bold = re.search(r"<strong>(.*?)</strong>", summary or "", re.I | re.S)
            if bold:
                title = _clean(bold.group(1))
            elif title.lower().startswith("december") or title.lower().startswith("november"):
                title = _clean(re.sub(r"<[^>]+>", " ", summary))[:110] or title
        if kind == "google-news" or "news.google.com/" in link:
            link = _resolve_google_news(link)
            if title.endswith(" - Perplexity"):
                title = title[: -len(" - Perplexity")]
        when = _parse_when(en)
        item = _item(title, link, summary, when, lab, feed.get("name") or lab)
        if item:
            out.append(item)
    return out


def _parse_grok_news(url, lab="SpaceXSI"):
    try:
        status, _, body, final = _http_get(url, timeout=20, ua=BROWSER_UA)
    except Exception as e:
        return False, [], str(e)
    if status != 200:
        return False, [], f"HTTP {status}"
    html_text = body.decode("utf-8", "ignore")
    items, seen = [], set()
    for href, inner in re.findall(r'<a[^>]+href="(/news/[^"]+)"[^>]*>([\s\S]*?)</a>', html_text):
        if href in seen or href.rstrip("/") == "/news":
            continue
        seen.add(href)
        text = _clean(inner)
        m = re.search(r"(\d{1,2} \w{3,9} 20\d{2})", text)
        when = None
        if m:
            stamp = m.group(1).replace("Sept ", "Sep ")
            for fmt in ("%d %b %Y", "%d %B %Y"):
                try:
                    when = dt.datetime.strptime(stamp, fmt).replace(tzinfo=IST)
                    break
                except ValueError:
                    continue
        if when is None:
            continue
        after = text.split(m.group(1), 1)[-1]
        after = re.sub(r"^\s*\d+\s*min read\s*", "", after).strip()
        after = re.sub(r"^(Grok(?: Build| Bot| Voice| Image| API)?|Imagine)\s+", "", after)
        after = re.sub(r"\s+Read( the post)?\.?$", "", after).strip()
        title = re.split(r"(?<=[.!?])\s+", after, maxsplit=1)[0] if after else text
        title = re.sub(r"^(Grok(?: Build| Bot| Voice| Image| API)?|Imagine)\s+", "", title).strip()
        if " The " in title and len(title) > 80:
            title = title.split(" The ", 1)[0].strip()
        link = urllib.request.urljoin(final, href)
        item = _item(title, link, text, when, lab, "Grok News")
        if item:
            items.append(item)
    items.sort(key=lambda x: x["sort"], reverse=True)
    return bool(items), items, "" if items else "no news cards found"


def _anthropic_summaries(items):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key or not items:
        return items
    payload = [
        {"n": i, "title": it["title"], "lab": it["lab"], "summary": it["summary"]}
        for i, it in enumerate(items, 1)
    ]
    system = (
        "You write one or two short sentences for official AI lab updates on kunalai.in. "
        "Plain English. No em dashes. Use only the title and the given summary. Never invent facts."
    )
    user = "Rewrite each summary in 1 or 2 lines.\n" + json.dumps(payload, ensure_ascii=False)
    try:
        cfg = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    except Exception:
        cfg = {}
    for model in cfg.get("ai_models", ["claude-sonnet-5-5"]):
        try:
            body = json.dumps({
                "model": model,
                "max_tokens": 2500,
                "system": system,
                "messages": [{"role": "user", "content": user + '\nReply with JSON only: {"items":[{"n":1,"summary":"..."}]}'}],
            }).encode()
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/messages",
                data=body,
                headers={
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=90) as r:
                resp = json.loads(r.read().decode("utf-8"))
            text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
            text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
            m = re.search(r"\{.*\}", text, re.S)
            data = json.loads(m.group(0) if m else text)
            by_n = {int(x.get("n", 0)): _clean(x.get("summary")) for x in data.get("items") or [] if isinstance(x, dict)}
            for i, it in enumerate(items, 1):
                if by_n.get(i) and 40 <= len(by_n[i]) <= 280:
                    it["summary"] = by_n[i]
            print(f"key developments summaries written with {model}")
            return items
        except Exception as e:
            print(f"key developments AI summary with {model} not used: {e}")
    return items


def _dedupe(items):
    out, seen = [], set()
    for it in items:
        key = re.sub(r"\W+", "", (it.get("title") or "").lower())[:70]
        link = (it.get("link") or "").split("?")[0].rstrip("/").lower()
        if not key or key in seen or link in seen:
            continue
        seen.add(key)
        seen.add(link)
        out.append(it)
    return out


def _mix_labs(items, limit=8):
    """Keep the frontier tab from filling with a single lab."""
    buckets = {}
    for it in items:
        buckets.setdefault(it.get("lab") or "Lab", []).append(it)
    picked, used = [], set()
    while len(picked) < limit and any(buckets.values()):
        progressed = False
        for lab in list(buckets):
            if not buckets[lab]:
                continue
            it = buckets[lab].pop(0)
            key = it.get("link")
            if key in used:
                continue
            used.add(key)
            picked.append(it)
            progressed = True
            if len(picked) >= limit:
                break
        if not progressed:
            break
    picked.sort(key=lambda x: x.get("sort") or 0, reverse=True)
    return picked


def collect_tab(tab_id):
    live, dead, collected = [], [], []
    for feed in TAB_FEEDS[tab_id]:
        urls = [feed["url"]] + FEED_FALLBACKS.get(feed["url"], [])
        used = None
        last_err = ""
        for url in urls:
            kind = feed.get("kind") or "rss"
            html_news = kind == "grok-news" or any(host in url for host in ("grok.com/news", "spacexsi.com/news", "x.ai/news"))
            if html_news:
                ok, items, err = _parse_grok_news(url, feed.get("lab") or "SpaceXSI")
                if ok:
                    used = {"name": feed["name"], "url": url, "status": 200, "items": len(items)}
                    collected.extend(items)
                    break
                last_err = err
                continue
            ok, status, entries, final, err = probe_feed(url)
            if not ok:
                last_err = err or f"HTTP {status}"
                print(f"key developments feed dropped: {feed['name']} {url} ({last_err})")
                continue
            trial = dict(feed)
            trial["url"] = final or url
            items = _entries_from_rss(trial, entries)
            if not items:
                last_err = "parsed but no usable items"
                continue
            used = {"name": feed["name"], "url": trial["url"], "status": status, "items": len(items)}
            collected.extend(items)
            break
        if used:
            live.append(used)
            print(f"key developments feed live: {used['name']} -> {used['url']} ({used['items']} items)")
        else:
            dead.append({"name": feed["name"], "url": feed["url"], "error": last_err})
    cutoff = _now() - dt.timedelta(days=60)
    recent = [it for it in collected if (it.get("sort") or 0) >= cutoff.timestamp()]
    pool = recent if len(_dedupe(recent)) >= 5 else collected
    pool.sort(key=lambda x: x.get("sort") or 0, reverse=True)
    pool = _dedupe(pool)
    if tab_id == "google":
        keys = ("ai", "gemini", "deepmind", "gemma", "veo", "imagen")
        filtered = [it for it in pool if any(k in (it.get("title") or "").lower() for k in keys)]
        if len(filtered) >= 5:
            pool = filtered
    if tab_id == "frontier":
        picked = _mix_labs(pool, 8)
    else:
        picked = pool[:8]
    if len(picked) < 5:
        picked = pool[:8]
    for it in picked:
        it.pop("sort", None)
    return picked, live, dead


def collect_key_developments(today=None):
    today = today or _now().date()
    tabs = {}
    report = {"live": {}, "dead": {}}
    all_items = []
    for tab_id, label in TABS:
        items, live, dead = collect_tab(tab_id)
        tabs[tab_id] = {
            "id": tab_id,
            "label": label,
            "items": items,
        }
        report["live"][tab_id] = live
        report["dead"][tab_id] = dead
        all_items.extend(items)
        print(f"key developments {label}: {len(items)} items from {len(live)} live feeds")
    flat = _anthropic_summaries(all_items)
    # Write enhanced summaries back onto tabs.
    by_link = {it["link"]: it for it in flat}
    for tab in tabs.values():
        tab["items"] = [by_link.get(it["link"], it) for it in tab["items"]]
    payload = {
        "date": today.isoformat() if hasattr(today, "isoformat") else str(today),
        "tabs": tabs,
        "feeds": report,
    }
    bank_path = ROOT / "data" / "daily.json"
    try:
        bank = json.loads(bank_path.read_text(encoding="utf-8"))
    except Exception:
        bank = {}
    bank["key_developments"] = payload
    bank_path.write_text(json.dumps(bank, ensure_ascii=False, indent=1), encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = collect_key_developments()
    for tab_id, tab in data["tabs"].items():
        print(tab_id, len(tab["items"]))
