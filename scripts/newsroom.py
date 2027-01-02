#!/usr/bin/env python3
"""Daily newsroom for kunalai.in.

Bot-fed mode is the default. The morning job captures watch-desk feeds,
dedupes them and writes a candidates file with rule scores. No secret is
required. Finished stories arrive as JSON in newsroom/inbox/ and publish
only after the automatic gate. An Anthropic writer runs only when
ANTHROPIC_API_KEY is set; otherwise that path is skipped.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from story_io import (  # noqa: E402
    CORRECTIONS, HELD, IST, NEWSROOM, REQUIRED, STORIES, dump_story, fear_test,
    is_high_stakes, load_stories, load_story, normalize_story, now_ist, published_stories,
    sentence_case, validate_story,
)

INBOX = NEWSROOM / "inbox"
CANDIDATES = NEWSROOM / "candidates"
BOT_BLOCK = {401, 403, 429}
REQUIRED_SECTIONS = ("the signal", "what it changes", "what to do", "what we don't know")

try:
    import feedparser
except ImportError:
    feedparser = None

CFG = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
FEEDS = json.loads((NEWSROOM / "feeds.json").read_text(encoding="utf-8"))
UA = "Mozilla/5.0 (compatible; kunalai-newsroom/1.0; +https://kunalai.in)"
BANNED = ["your money is next", "jobs are gone", "ai can steal your entire bank balance"]
HIGH_STAKES_WORDS = re.compile(
    r"\b(bank|deposit|insurance|fraud|health|medical|legal|security|cyber|hack|encryption)\b",
    re.I,
)


def log(msg):
    print(msg, flush=True)


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        return resp.geturl(), resp.status, raw, resp.headers.get("content-type", "")


def visible_text(raw: bytes) -> str:
    text = raw.decode("utf-8", "replace")
    text = re.sub(r"(?is)<script[^>]*>.*?</script>|<style[^>]*>.*?</style>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:70] or "story")


def capture_signals():
    signals = []
    errors = []
    for feed in FEEDS["watch_desk"]:
        try:
            if feed["kind"] == "rss" and feedparser:
                parsed = feedparser.parse(feed["url"], request_headers={"User-Agent": UA})
                entries = parsed.entries[:8]
                if not entries:
                    final, status, raw, _ = fetch(feed["url"])
                    errors.append({"feed": feed["id"], "error": f"empty rss status={status} final={final}"})
                    continue
                for entry in entries:
                    link = entry.get("link") or ""
                    title = entry.get("title") or ""
                    summary = visible_text((entry.get("summary") or entry.get("description") or "").encode())
                    published = entry.get("published") or entry.get("updated") or ""
                    if title and link:
                        signals.append({
                            "feed": feed["id"], "source": feed["name"], "role": feed["role"],
                            "title": title.strip(), "url": link.strip(), "summary": summary[:500],
                            "published": published, "beat_hint": feed.get("beat_hint"),
                        })
            else:
                final, status, raw, ctype = fetch(feed["url"])
                text = visible_text(raw)
                title = feed["name"]
                m = re.search(r"<title[^>]*>(.*?)</title>", raw.decode("utf-8", "replace"), re.I | re.S)
                if m:
                    title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
                signals.append({
                    "feed": feed["id"], "source": feed["name"], "role": feed["role"],
                    "title": title, "url": final, "summary": text[:500],
                    "published": "", "beat_hint": feed.get("beat_hint"),
                })
                # HTML watch pages still count as one signal; RSS is preferred.
        except Exception as exc:  # noqa: BLE001
            errors.append({"feed": feed["id"], "error": str(exc)})
    return signals, errors


def dedupe(signals):
    seen = set()
    out = []
    for item in signals:
        key = hashlib.sha1((item["url"].split("?")[0].rstrip("/") + "|" + item["title"].lower()).encode()).hexdigest()
        title_key = re.sub(r"[^a-z0-9]+", "", item["title"].lower())[:80]
        if key in seen or title_key in seen:
            continue
        seen.add(key)
        seen.add(title_key)
        out.append(item)
    return out[: FEEDS["limits"]["max_signals"]]


def existing_urls():
    urls = set()
    for story in load_stories(STORIES) + load_stories(HELD):
        for url in story.get("original_source_urls") or []:
            urls.add(url.rstrip("/"))
        urls.add(story.get("canonical_slug"))
    return urls


def grade_signal(item, corroboration):
    role = item.get("role")
    if role == "primary" and corroboration:
        return "A"
    if role == "primary":
        return "A" if item.get("feed") in {"pib", "ilo", "hai"} else "B"
    if corroboration:
        return "B"
    if role in {"news", "analysis", "conversation"}:
        return "B"
    return "C"


def score_signal(item, grade):
    title = (item.get("title") or "") + " " + (item.get("summary") or "")
    human = 16
    if re.search(r"\b(job|jobs|work|worker|money|bank|brand|ads?|advertis|family|privacy|school|health|consumer|customer|people)\b", title, re.I):
        human = 21
    if re.search(r"\b(india|indian|rbi|dicgc)\b", title, re.I):
        human = min(25, human + 4)
    evidence = {"A": 25, "B": 18, "C": 5}[grade]
    novelty = 12 if item.get("published") else 8
    action = 16
    if re.search(r"\b(how|what|check|guide|rule|should|can|need)\b", title, re.I):
        action = 18
    share = 8 if human >= 21 else 6
    lens = 4 if re.search(r"\b(brand|market|customer|trust|work|human)\b", title, re.I) else 3
    total = human + evidence + novelty + action + share + lens
    return {
        "human": human, "evidence": evidence, "novelty": novelty,
        "action": action, "share": share, "lens": lens, "total": total,
    }


def find_corroboration(item, pool):
    words = set(re.findall(r"[a-z0-9]{4,}", item["title"].lower()))
    hits = []
    for other in pool:
        if other["url"] == item["url"]:
            continue
        other_words = set(re.findall(r"[a-z0-9]{4,}", other["title"].lower()))
        if len(words & other_words) >= 3:
            hits.append(other["url"])
    return hits[:3]


def anthropic_write(item, grade, score):
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        return None
    prompt = f"""You write for kunalai.in. Use ONLY the source title, summary and URL below. Never invent numbers, quotes, dates or sources.
If a fact is not in the source text, omit it.
Headline must be specific and calm. Never use fear bait such as "your money is next" or "jobs are gone".
Return JSON with keys: headline, dek, takeaway, why_it_matters, what_is_unknown, beat, lens, type, body.
beat must be one of work-money, brands-business, life-trust.
lens must be opportunity or caution.
type must be analysis, signal, explainer, test or opinion.
body must contain markdown headings: The signal, What it changes, What to do, What we don't know, Evidence.
The signal lead must be about 25 words.

SOURCE: {item['source']}
TITLE: {item['title']}
URL: {item['url']}
DATE: {item.get('published')}
SUMMARY: {item.get('summary')}
GRADE: {grade}
SCORE: {score['total']}
"""
    models = CFG.get("ai_models", ["claude-sonnet-5-5"])
    for model in models:
        try:
            body = json.dumps({
                "model": model,
                "max_tokens": 1800,
                "messages": [{"role": "user", "content": prompt}],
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
            with urllib.request.urlopen(req, timeout=90) as resp:
                payload = json.loads(resp.read().decode())
            text = "".join(b.get("text", "") for b in payload.get("content", []) if b.get("type") == "text")
            match = re.search(r"\{.*\}", text, re.S)
            data = json.loads(match.group(0) if match else text)
            data["model"] = model
            return data
        except Exception as exc:  # noqa: BLE001
            log(f"LLM write failed on {model}: {exc}")
    return None


def fallback_write(item, grade):
    beat = item.get("beat_hint") or "life-trust"
    lens = "caution" if HIGH_STAKES_WORDS.search(item["title"] + " " + item.get("summary", "")) else "opportunity"
    headline = item["title"].strip()
    dek = (item.get("summary") or headline)[:220]
    body = f"""## The signal

{item['source']} published “{headline}”. This draft uses only that source title and summary.

## What it changes

**Proven:** The linked source exists and was captured by the newsroom.

**Plausible, not proven:** The wider consequence for readers still needs a closer reading of the original page.

## What to do

Open the original source and check the date, the claim and who is affected before you change a decision.

## What we don't know

This automated draft does not add facts beyond the captured source text.

## Evidence

- [{item['source']}: {headline}]({item['url']})
"""
    return {
        "headline": headline,
        "dek": dek,
        "takeaway": "Read the original source and check the date before acting.",
        "why_it_matters": dek,
        "what_is_unknown": "The automated draft has not independently confirmed every detail on the source page.",
        "beat": beat,
        "lens": lens,
        "type": "signal",
        "body": body,
        "model": "rules",
    }


def make_story(item, grade, score, written, status):
    now = now_ist()
    slug = slugify(written["headline"])
    story_id = f"s-{now.strftime('%Y%m%d')}-{slug[:40]}"
    return {
        "id": story_id,
        "canonical_slug": slug,
        "headline": sentence_case(written["headline"]),
        "dek": written["dek"],
        "published_at_ist": now.isoformat(timespec="seconds"),
        "updated_at": now.isoformat(timespec="seconds"),
        "author_id": "kunal-mukherjee",
        "type": written.get("type") if written.get("type") in {"analysis", "signal", "explainer", "test", "opinion"} else "signal",
        "beat": written.get("beat") if written.get("beat") in {"work-money", "brands-business", "life-trust"} else "life-trust",
        "subbeat": item.get("feed") or "",
        "lens": written.get("lens") if written.get("lens") in {"opportunity", "caution"} else "caution",
        "utility_flag": False,
        "startup_flag": False,
        "subject": item["title"],
        "original_source_urls": [item["url"]],
        "source_type": item.get("role") or "news",
        "source_pubdate": item.get("published") or now.date().isoformat(),
        "quote_exact": "",
        "attribution": item.get("source") or "",
        "timestamp": "",
        "corroboration": item.get("corroboration") or [],
        "evidence_status": grade,
        "fact_claims": [item["title"]],
        "confidence": "medium" if grade == "B" else "high",
        "why_it_matters": written["why_it_matters"],
        "takeaway": written["takeaway"],
        "who_benefits": "Readers who check the original source.",
        "who_bears_risk": "Readers who act on a headline alone.",
        "what_is_unknown": written["what_is_unknown"],
        "geography": "Global",
        "visual_rights": "Typographic card. No unlicensed image.",
        "related_ids": [],
        "newsletter_id": "",
        "seo_title": sentence_case(written["headline"])[:70],
        "seo_description": written["dek"][:155],
        "og_image": "https://kunalai.in/og-image.png",
        "corrections": [],
        "status": status,
        "score": score,
        "homepage_lead": False,
        "evergreen": False,
        "_body": written["body"],
    }


def gate(story):
    reasons = []
    if story["evidence_status"] == "C":
        reasons.append("grade C is never published")
    fear = fear_test(story)
    if not fear["ok"]:
        reasons.extend(fear["notes"])
    blob = (story["headline"] + " " + story.get("_body", "")).lower()
    for phrase in BANNED:
        if phrase in blob:
            reasons.append(f"banned framing: {phrase}")
    if is_high_stakes(story) and story["evidence_status"] != "A":
        reasons.append("high-stakes claim held: financial, health, legal or security stories publish only at grade A")
    errors = validate_story(story)
    reasons.extend(errors)
    return reasons


def write_story(story, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    body = story.pop("_body")
    path = folder / f"{story['canonical_slug']}.md"
    path.write_text(dump_story(story, body), encoding="utf-8")
    story["_body"] = body
    corr = CORRECTIONS / f"{story['id']}.json"
    if not corr.exists():
        corr.write_text(json.dumps({"story_id": story["id"], "corrections": []}, indent=2) + "\n", encoding="utf-8")
    return path


def derivatives(stories, day):
    out_dir = NEWSROOM / "derivatives" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    reels = []
    linkedin = []
    newsletter = []
    for i, story in enumerate(stories[:3], 1):
        reels.append({
            "slot": i,
            "story_id": story["id"],
            "hook": story["headline"],
            "payoff": story["takeaway"],
            "seconds": 30,
            "channel": "WHAT THE AI!? Instagram",
            "note": "Draft brief only. Do not post from this pipeline.",
        })
        linkedin.append({
            "story_id": story["id"],
            "angle": story["why_it_matters"],
            "question": story["takeaway"],
            "channel": "Kunal Mukherjee LinkedIn",
            "note": "Draft angle only. Do not post from this pipeline.",
        })
        newsletter.append({
            "story_id": story["id"],
            "headline": story["headline"],
            "takeaway": story["takeaway"],
        })
    (out_dir / "reels.json").write_text(json.dumps(reels, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "linkedin.json").write_text(json.dumps(linkedin, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "newsletter-candidates.json").write_text(json.dumps(newsletter, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_dir


def saturday_newsletter(day):
    today = dt.date.fromisoformat(day)
    if today.weekday() != 5:
        return None
    stories = published_stories()[:6]
    if not stories:
        return None
    slug = f"week-of-{day}"
    path = ROOT / "newsletter" / f"{slug}.md"
    if path.exists():
        return path
    lines = [
        "---",
        f"title: What the AI!? for the week of {day}",
        f"date: {day}",
        "topic: Weekly",
        "summary: One important idea from the week's stories, with a human point of view.",
        "---",
        "",
        "**THINK.** What changed this week.",
        "",
        "**LEARN.** Why it matters for work, money, brands or daily life.",
        "",
        "**DO.** One proportionate action.",
        "",
    ]
    for story in stories:
        lines.append(f"## {story['headline']}")
        lines.append("")
        lines.append(story.get("dek") or "")
        lines.append("")
        lines.append(f"What you can do: {story.get('takeaway')}")
        lines.append("")
        lines.append(f"[Read the story](https://kunalai.in/stories/{story['canonical_slug']}/)")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def balance_snapshot(stories):
    recent = stories[:28]
    beats = {"brands-business": 0, "work-money": 0, "life-trust": 0}
    lens = {"opportunity": 0, "caution": 0}
    for story in recent:
        beats[story.get("beat")] = beats.get(story.get("beat"), 0) + 1
        lens[story.get("lens")] = lens.get(story.get("lens"), 0) + 1
    snap = {"date": now_ist().date().isoformat(), "beats": beats, "lens": lens, "n": len(recent)}
    (NEWSROOM / "balance.json").write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    return snap


def guess_lens(item):
    text = f"{item.get('title') or ''} {item.get('summary') or ''}"
    if HIGH_STAKES_WORDS.search(text) or re.search(r"\b(risk|warn|fraud|privacy|ban|harm)\b", text, re.I):
        return "caution"
    return "opportunity"


def write_candidates(day, unique, ranked_lookup, errors):
    CANDIDATES.mkdir(parents=True, exist_ok=True)
    rows = []
    for item in unique:
        score = ranked_lookup.get(item["url"]) or {}
        rows.append({
            "headline": item["title"],
            "source_url": item["url"],
            "source_name": item["source"],
            "published_date": item.get("published") or "",
            "beat_guess": item.get("beat_hint") or "life-trust",
            "lens_guess": guess_lens(item),
            "rule_score": (score.get("score") or {}).get("total"),
            "evidence_grade_guess": score.get("grade"),
        })
    rows.sort(key=lambda r: r.get("rule_score") or 0, reverse=True)
    payload = {
        "date": day,
        "generated_at_ist": now_ist().isoformat(timespec="seconds"),
        "note": "Rule-scored watch-desk candidates for the morning bot. No model key is required.",
        "feed_errors": errors,
        "candidates": rows,
    }
    path = CANDIDATES / f"{day}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"Wrote {path.relative_to(ROOT)} ({len(rows)} candidates)")
    return path


def check_source_url(url):
    headers = {"User-Agent": UA, "Accept": "*/*"}
    last = None
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return {"url": url, "status": resp.status, "ok": 200 <= resp.status < 400, "note": ""}
        except urllib.error.HTTPError as exc:
            last = exc.code
            if exc.code in BOT_BLOCK:
                return {"url": url, "status": exc.code, "ok": True, "note": "bot-block, not fatal"}
            if method == "HEAD":
                continue
            return {"url": url, "status": exc.code, "ok": False, "note": f"HTTP {exc.code}"}
        except Exception as exc:  # noqa: BLE001
            last = str(exc)
            if method == "HEAD":
                continue
            return {"url": url, "status": None, "ok": False, "note": str(exc)}
    return {"url": url, "status": last, "ok": False, "note": "source check failed"}


def load_inbox_file(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("inbox file must be a JSON object")
    body = data.pop("body", "")
    ledger = data.pop("ledger", None)
    story = data
    story["_body"] = body
    story["_path"] = str(path)
    story["ledger"] = ledger
    return normalize_story(story), ledger


def section_errors(story):
    body = str(story.get("_body") or "").lower()
    missing = []
    for name in REQUIRED_SECTIONS:
        if name in body:
            continue
        if name == "what we don't know" and "what we do not know" in body:
            continue
        missing.append(name)
    return [f"missing section: {name}" for name in missing]


def hold_inbox(story, reasons, source_path: Path):
    HELD.mkdir(parents=True, exist_ok=True)
    slug = story.get("canonical_slug") or source_path.stem
    held = {k: v for k, v in story.items() if not str(k).startswith("_")}
    held["status"] = "held"
    held["hold_reasons"] = reasons
    held["body"] = story.get("_body") or ""
    (HELD / f"{slug}.json").write_text(json.dumps(held, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    source_path.unlink(missing_ok=True)
    log(f"HELD {slug}: {reasons}")


def publish_inbox(dry_run=False):
    INBOX.mkdir(parents=True, exist_ok=True)
    files = sorted(INBOX.glob("*/*.json"))
    report = {"checked": [], "published": [], "held": [], "site_changed": False}
    if not files:
        log("Inbox empty; site stays as it was.")
        return report
    for path in files:
        reasons = []
        notes = []
        try:
            story, ledger = load_inbox_file(path)
        except Exception as exc:  # noqa: BLE001
            reasons.append(f"invalid JSON: {exc}")
            story = {"canonical_slug": path.stem, "_body": ""}
            ledger = None
        if not reasons:
            for key in REQUIRED:
                if key not in story:
                    reasons.append(f"missing {key}")
            if not story.get("_body"):
                reasons.append("missing body")
            if ledger is None:
                reasons.append("missing ledger")
            reasons.extend(section_errors(story))
            reasons.extend(validate_story(story))
            reasons.extend(gate(story))
            for url in story.get("original_source_urls") or []:
                result = check_source_url(url)
                notes.append(result)
                if not result["ok"]:
                    reasons.append(f"source did not return 200: {url} ({result['note']})")
                elif result["note"]:
                    log(f"NOTE {url}: {result['note']}")
        reasons = list(dict.fromkeys(reasons))
        entry = {
            "file": str(path.relative_to(ROOT)),
            "slug": story.get("canonical_slug"),
            "reasons": reasons,
            "sources": notes,
        }
        report["checked"].append(entry)
        if dry_run:
            log(("WOULD HOLD " if reasons else "WOULD PUBLISH ") + str(path.relative_to(ROOT)) + (f" {reasons}" if reasons else ""))
            continue
        if reasons:
            hold_inbox(story, reasons, path)
            report["held"].append(entry)
            continue
        story["status"] = "published"
        story["refreshed_at"] = now_ist().isoformat(timespec="seconds")
        story["updated_at"] = story.get("updated_at") or story["refreshed_at"]
        story.pop("_path", None)
        story.pop("ledger", None)
        write_story(story, STORIES)
        if ledger:
            ledger_dir = NEWSROOM / "ledger"
            ledger_dir.mkdir(parents=True, exist_ok=True)
            ledger_path = ledger_dir / f"{story.get('canonical_slug')}.json"
            ledger_path.write_text(
                json.dumps({"story_id": story.get("id"), "entries": ledger}, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        path.unlink(missing_ok=True)
        report["published"].append(story.get("canonical_slug"))
        report["site_changed"] = True
        log(f"PUBLISHED {story.get('canonical_slug')} from inbox")
    runs = NEWSROOM / "runs"
    runs.mkdir(exist_ok=True)
    out = runs / f"{now_ist().date().isoformat()}-inbox{'-dry' if dry_run else ''}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not report["published"] and not dry_run:
        log("No inbox story passed; site stays as it was.")
    return report


def run(dry_run=False):
    started = now_ist()
    day = started.date().isoformat()
    log(f"Newsroom start {started.isoformat()} dry_run={dry_run}")
    signals, errors = capture_signals()
    log(f"Captured {len(signals)} raw signals; feed errors: {len(errors)}")
    unique = dedupe(signals)
    log(f"After dedupe: {len(unique)} signals")
    known = existing_urls()
    ledger = []
    ranked = []
    for item in unique:
        corr = find_corroboration(item, unique)
        item["corroboration"] = corr
        grade = grade_signal(item, corr)
        score = score_signal(item, grade)
        row = {**item, "grade": grade, "score": score, "claim": item["title"], "scope": item.get("summary", "")[:240]}
        ledger.append(row)
        if item["url"].rstrip("/") in known:
            row["decision"] = "duplicate-of-published"
            continue
        if grade == "C":
            row["decision"] = "veto-grade-c"
            continue
        if score["total"] < FEEDS["limits"]["shortlist"]:
            row["decision"] = "below-threshold"
            continue
        ranked.append(row)
    ranked.sort(key=lambda r: r["score"]["total"], reverse=True)
    log(f"Shortlist {len(ranked)} candidates scoring 75+")
    by_url = {row["url"]: row for row in ledger}
    candidates_path = write_candidates(day, unique, by_url, errors)

    published_today = []
    held_today = []
    weekday = started.weekday() < 5
    lead_needed = 1 if weekday else 0
    signal_slots = 2
    llm_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not dry_run and not llm_key:
        log("No ANTHROPIC_API_KEY; skipping the optional model writer.")
    for row in ranked:
        if dry_run:
            row["decision"] = "dry-run-shortlist"
            continue
        if not llm_key:
            row["decision"] = "bot-fed-candidates-only"
            continue
        if lead_needed <= 0 and signal_slots <= 0:
            row["decision"] = "held-capacity"
            continue
        written = anthropic_write(row, row["grade"], row["score"])
        if not written:
            row["decision"] = "held-llm-failed"
            log("Optional LLM call failed; leaving this candidate for the bot and publishing nothing from the model.")
            break
        want_lead = lead_needed > 0 and row["score"]["total"] >= FEEDS["limits"]["lead"]
        status = "published"
        story = make_story(row, row["grade"], row["score"], written, status)
        if want_lead:
            story["type"] = "analysis"
            story["homepage_lead"] = True
        reasons = gate(story)
        if reasons:
            story["status"] = "held"
            story["hold_reasons"] = reasons
            write_story(story, HELD)
            held_today.append({"id": story["id"], "reasons": reasons})
            row["decision"] = "held"
            log(f"HELD {story['canonical_slug']}: {reasons}")
            continue
        # Quiet quality: only publish if takeaway and source exist.
        write_story(story, STORIES)
        published_today.append(story["id"])
        row["decision"] = "published"
        if want_lead:
            lead_needed -= 1
        else:
            signal_slots -= 1
        log(f"PUBLISHED {story['canonical_slug']} score={row['score']['total']} grade={row['grade']}")

    if not published_today and not dry_run:
        evergreen = [s for s in published_stories() if s.get("evergreen")]
        log(f"Quiet day: keeping {len(evergreen)} evergreen stories on the site; no padding.")

    NEWSROOM.joinpath("ledger").mkdir(exist_ok=True)
    ledger_path = NEWSROOM / "ledger" / f"{day}.json"
    ledger_path.write_text(json.dumps({"captured": ledger, "errors": errors}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    published = published_stories()
    balance = balance_snapshot(published)
    deriv_src = [s for s in published if s.get("id") in published_today] or published[:3]
    deriv_dir = derivatives(deriv_src, day)
    nl = None if dry_run else saturday_newsletter(day)

    report = {
        "started": started.isoformat(),
        "dry_run": dry_run,
        "raw_signals": len(signals),
        "unique_signals": len(unique),
        "feed_errors": errors,
        "shortlist": [
            {"title": r["title"], "url": r["url"], "grade": r["grade"], "score": r["score"]["total"], "decision": r.get("decision")}
            for r in ranked[:10]
        ],
        "published": published_today,
        "held": held_today,
        "balance": balance,
        "derivatives": str(deriv_dir.relative_to(ROOT)),
        "newsletter": str(nl.relative_to(ROOT)) if nl else None,
        "candidates": str(candidates_path.relative_to(ROOT)),
        "llm": bool(os.environ.get("ANTHROPIC_API_KEY", "").strip()),
    }
    runs = NEWSROOM / "runs"
    runs.mkdir(exist_ok=True)
    run_path = runs / f"{day}{'-dry' if dry_run else ''}.json"
    run_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(json.dumps({k: report[k] for k in ("raw_signals", "unique_signals", "published", "held", "llm")}, indent=2))
    log(f"Wrote {run_path.relative_to(ROOT)}")
    if len(unique) < FEEDS["limits"]["min_signals"]:
        log(f"Note: unique signals {len(unique)} is below the 30 target; feeds that failed are listed in the ledger.")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--capture", action="store_true", help="Capture feeds and write the candidates file.")
    parser.add_argument("--publish-inbox", action="store_true", help="Validate and publish inbox stories.")
    args = parser.parse_args()
    if args.publish_inbox:
        publish_inbox(dry_run=args.dry_run)
        if not args.dry_run:
            saturday_newsletter(now_ist().date().isoformat())
        return
    run(dry_run=args.dry_run)
    if not args.dry_run:
        publish_inbox(dry_run=False)
        saturday_newsletter(now_ist().date().isoformat())


if __name__ == "__main__":
    main()
