#!/usr/bin/env python3
"""Read the article behind each headline, politely, so nothing is written from a headline alone.

It asks robots.txt first, reads one page per article, waits between pages on the same site and keeps the text in
memory only. The text is used to write a short summary and to check its numbers. It is never saved or published.
If trafilatura is not installed, or a page will not open, the publisher's own feed summary is used instead.
"""
from __future__ import annotations

import time
import urllib.parse
import urllib.request
import urllib.robotparser

AGENT = "kunalai.in reader (+https://kunalai.in/standards.html)"
_robots, _last = {}, {}


def allowed(url):
    host = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(url))
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(host + "/robots.txt", headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=10) as r:
                rp.parse(r.read(400_000).decode("utf-8", "ignore").splitlines())
        except Exception:  # noqa: an unreadable robots.txt counts as a no
            rp = None
        _robots[host] = rp
    rp = _robots[host]
    return bool(rp and rp.can_fetch(AGENT, url))


def read_one(url, extract):
    if not url.startswith("https://") or "news.google.com" in url or not allowed(url):
        return ""
    host = urllib.parse.urlsplit(url).netloc
    wait = 2 - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=15) as r:
        page = r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", "ignore")
    return (extract(page, include_comments=False, include_tables=False) or "")[:6000]


def read_articles(news, budget=240):
    try:
        from trafilatura import extract
    except ImportError:
        print("trafilatura is not installed; using feed summaries only")
        return news
    start, got = time.time(), 0
    for it in news:
        if time.time() - start > budget:
            break
        try:
            it["text"] = read_one(it["link"], extract)
            got += bool(it["text"])
        except Exception as e:  # noqa
            print(f"could not read {it['source']}: {type(e).__name__}")
    print(f"read {got} of {len(news)} articles at the source")
    return news
