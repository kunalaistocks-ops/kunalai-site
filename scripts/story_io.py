#!/usr/bin/env python3
"""Load and validate Markdown/YAML stories for the kunalai.in newsroom."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
NEWSROOM = ROOT / "newsroom"
STORIES = NEWSROOM / "stories"
HELD = NEWSROOM / "held"
CORRECTIONS = NEWSROOM / "corrections"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

REQUIRED = [
    "id", "canonical_slug", "headline", "dek", "published_at_ist", "updated_at",
    "author_id", "type", "beat", "subbeat", "lens", "utility_flag", "startup_flag",
    "subject", "original_source_urls", "source_type", "source_pubdate",
    "quote_exact", "attribution", "timestamp", "corroboration", "evidence_status",
    "fact_claims", "confidence", "why_it_matters", "takeaway", "who_benefits",
    "who_bears_risk", "what_is_unknown", "geography", "visual_rights",
    "related_ids", "newsletter_id", "seo_title", "seo_description", "og_image",
    "corrections", "status",
]
TYPES = {"analysis", "signal", "explainer", "test", "opinion"}
BEATS = {"work-money", "brands-business", "life-trust"}
LENSES = {"opportunity", "caution", "risk"}
STATUSES = {"draft", "review", "published", "held"}
GRADES = {"A", "B", "C"}
HIGH_STAKES = re.compile(
    r"\b(bank|deposit|insurance|fraud|otp|password|health|medical|diagnos|"
    r"legal|court|lawsuit|security|cyber|hack|encryption|crypto|loan|invest|"
    r"tax|salary cut|layoff)\b",
    re.I,
)
BANNED = [
    "your money is next",
    "jobs are gone",
    "ai can steal your entire bank balance",
    "your savings are only insured",
]
NAMING = [
    (re.compile(r"\bMiko\b"), "name Emotix, never Miko"),
    (re.compile(r"ImagiNxt", re.I), "do not mention ImagiNxt"),
    (re.compile(r"What the AI(?!\s*!\?)", re.I), "newsletter name is What the AI!?"),
]


def now_ist():
    return dt.datetime.now(IST)


def parse_front_matter(text: str):
    if not text.startswith("---"):
        raise ValueError("story file must start with YAML front matter")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("unclosed YAML front matter")
    meta = yaml.safe_load(parts[1]) or {}
    body = parts[2].lstrip("\n")
    return meta, body


def dump_story(meta: dict, body: str) -> str:
    dumped = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True).strip()
    return f"---\n{dumped}\n---\n\n{body.rstrip()}\n"


PROPER_WORDS = {
    "ai": "AI",
    "wired": "WIRED",
    "ilo": "ILO",
    "dicgc": "DICGC",
    "rbi": "RBI",
    "sbi": "SBI",
    "hai": "HAI",
    "phd": "PhD",
    "indiaai": "IndiaAI",
    "iab": "IAB",
    "playstation": "PlayStation",
    "deepmind": "DeepMind",
    "gemini": "Gemini",
    "claude": "Claude",
    "anthropic": "Anthropic",
    "sonnet": "Sonnet",
    "opus": "Opus",
    "sony": "Sony",
    "meta": "Meta",
    "microsoft": "Microsoft",
    "stanford": "Stanford",
    "google": "Google",
    "india": "India",
    "indian": "Indian",
    "kantar": "Kantar",
    "titanium": "Titanium",
    "duplex": "Duplex",
    "fca": "FCA",
    "uk": "UK",
    "delhi": "Delhi",
    "january": "January",
    "february": "February",
    "march": "March",
    "april": "April",
    "may": "May",
    "june": "June",
    "july": "July",
    "august": "August",
    "september": "September",
    "october": "October",
    "november": "November",
    "december": "December",
    "monday": "Monday",
    "tuesday": "Tuesday",
    "wednesday": "Wednesday",
    "thursday": "Thursday",
    "friday": "Friday",
    "saturday": "Saturday",
    "sunday": "Sunday",
}
PROPER_PHRASES = [
    ("safe and trusted ai", "Safe and Trusted AI"),
    ("work trend index", "Work Trend Index"),
    ("state bank of india", "State Bank of India"),
    ("gemini live duplex", "Gemini Live Duplex"),
    ("gemini live", "Gemini Live"),
    ("gemini titanium", "Gemini Titanium"),
    ("ai index", "AI Index"),
    ("delhi high court", "Delhi High Court"),
    ("high court", "High Court"),
    ("supreme court", "Supreme Court"),
    ("united kingdom", "United Kingdom"),
    ("united states", "United States"),
    ("financial conduct authority", "Financial Conduct Authority"),
    ("reserve bank of india", "Reserve Bank of India"),
]


def sentence_case(text: str) -> str:
    """Sentence-case a headline while keeping proper nouns and acronyms."""
    raw = str(text or "").strip()
    if not raw:
        return raw
    protected = raw
    holders = []
    for phrase, canonical in PROPER_PHRASES:
        pattern = re.compile(re.escape(phrase), re.I)
        def keep(match, canonical=canonical):
            holders.append(canonical)
            return f"\x00{len(holders) - 1}\x00"
        protected = pattern.sub(keep, protected)
    parts = re.findall(r"\x00\d+\x00|[A-Za-z0-9]+(?:['’][A-Za-z]+)?|[^A-Za-z0-9\x00]+", protected)
    out = []
    cap_next = True
    for part in parts:
        held = re.fullmatch(r"\x00(\d+)\x00", part)
        if held:
            word = holders[int(held.group(1))]
            if cap_next:
                word = word[:1].upper() + word[1:]
            out.append(word)
            cap_next = False
            continue
        if not re.match(r"[A-Za-z0-9]", part):
            out.append(part)
            if re.search(r"[.?!]", part):
                cap_next = True
            continue
        suffix = ""
        base = part
        poss = re.search(r"['’]s$", part)
        if poss:
            suffix = part[poss.start():]
            base = part[:poss.start()]
        key = base.lower()
        if key in PROPER_WORDS:
            word = PROPER_WORDS[key]
        elif base.isupper() and len(base) > 1:
            word = base
        elif cap_next:
            word = base[:1].upper() + base[1:].lower()
        else:
            word = base.lower()
        out.append(word + suffix)
        cap_next = False
    return "".join(out)


def lens_key(story: dict) -> str:
    lens = str(story.get("lens") or "")
    if lens == "risk":
        return "caution"
    return lens


def card_fields(story: dict) -> dict:
    """Map inbox aliases onto the fields the story cards and pages render."""
    claims = story.get("fact_claims") or []
    what = story.get("what_it_means") or story.get("impact") or story.get("takeaway") or story.get("dek") or ""
    fact = story.get("fact") or (claims[0] if claims else "") or story.get("dek") or ""
    why = story.get("why") or story.get("why_it_matters") or ""
    action = story.get("action") or story.get("takeaway") or ""
    refreshed = story.get("refreshed_at") or story.get("updated_at") or story.get("published_at_ist") or ""
    return {
        "what_it_means": str(what),
        "fact": str(fact),
        "why": str(why),
        "action": str(action),
        "refreshed_at": str(refreshed),
        "lens": lens_key(story),
    }


def normalize_story(story: dict) -> dict:
    fields = card_fields(story)
    story["lens"] = fields["lens"] or story.get("lens")
    story["what_it_means"] = fields["what_it_means"]
    story["fact"] = fields["fact"]
    story["why"] = fields["why"]
    story["action"] = fields["action"]
    story["refreshed_at"] = fields["refreshed_at"]
    if not story.get("why_it_matters"):
        story["why_it_matters"] = fields["why"]
    if not story.get("takeaway"):
        story["takeaway"] = fields["action"]
    if story.get("headline"):
        story["headline"] = sentence_case(story["headline"])
    return story


def load_story(path: Path) -> dict:
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
    meta["_body"] = body
    meta["_path"] = str(path)
    return normalize_story(meta)


def load_stories(folder: Path | None = None, status: str | None = None) -> list[dict]:
    folder = folder or STORIES
    if not folder.exists():
        return []
    out = []
    for path in sorted(folder.glob("*.md")):
        if path.name.startswith("_"):
            continue
        story = load_story(path)
        if status and story.get("status") != status:
            continue
        out.append(story)
    out.sort(key=lambda s: str(s.get("published_at_ist") or ""), reverse=True)
    return out


def published_stories() -> list[dict]:
    stories = [s for s in load_stories(STORIES) if s.get("status") == "published"]

    def sort_key(story):
        stamp = str(story.get("published_at_ist") or "")
        order = story.get("edition_order")
        try:
            order_n = int(order)
        except (TypeError, ValueError):
            order_n = 999
        return (stamp[:10], -order_n, stamp)

    stories.sort(key=sort_key, reverse=True)
    return stories


def validate_story(story: dict) -> list[str]:
    errors = []
    for key in REQUIRED:
        if key not in story:
            errors.append(f"missing {key}")
    if story.get("type") not in TYPES:
        errors.append("bad type")
    if story.get("beat") not in BEATS:
        errors.append("bad beat")
    if story.get("lens") not in LENSES:
        errors.append("bad lens")
    if story.get("status") not in STATUSES:
        errors.append("bad status")
    grade = str(story.get("evidence_status") or "")
    if grade not in GRADES:
        errors.append("bad evidence_status")
    if grade == "C" and story.get("status") == "published":
        errors.append("grade C cannot be published")
    urls = story.get("original_source_urls") or []
    if not urls:
        errors.append("no original source")
    text = " ".join([
        str(story.get("headline") or ""),
        str(story.get("dek") or ""),
        str(story.get("_body") or ""),
        str(story.get("takeaway") or ""),
    ]).lower()
    for phrase in BANNED:
        if phrase in text:
            errors.append(f"banned framing: {phrase}")
    named = " ".join([
        str(story.get("headline") or ""),
        str(story.get("dek") or ""),
        str(story.get("_body") or ""),
        str(story.get("takeaway") or ""),
        str(story.get("what_it_means") or ""),
    ])
    for pattern, note in NAMING:
        if pattern.search(named):
            errors.append(note)
    errors.extend(standing_rule_errors(story))
    return errors


def source_domain(url: str) -> str:
    host = (urlparse(str(url or "")).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def standing_rule_errors(story: dict) -> list[str]:
    """Kunal's standing publish rules. A failure holds the story."""
    errors = []
    action = str(story.get("action") or story.get("takeaway") or "").strip()
    if not action:
        errors.append("missing reader action: one thing you can do today")
    updates = story.get("updates_checked")
    if not isinstance(updates, dict) or not str(updates.get("date") or "").strip() or not str(updates.get("note") or "").strip():
        errors.append("updates and corrections were not checked")
    ledger = story.get("ledger")
    if ledger is None:
        ledger = story.get("_ledger")
    if not isinstance(ledger, list) or not ledger:
        errors.append("missing ledger")
        return errors
    domains = set()
    official = False
    for url in story.get("original_source_urls") or []:
        domain = source_domain(url)
        if domain:
            domains.add(domain)
    for entry in ledger:
        if not isinstance(entry, dict):
            errors.append("ledger entry is not an object")
            continue
        if entry.get("full_text_read") is not True:
            errors.append("ledger source was not recorded as fully read")
        if entry.get("official") is True:
            official = True
        domain = source_domain(entry.get("source_url"))
        if domain:
            domains.add(domain)
        for url in entry.get("corroboration") or []:
            domain = source_domain(url)
            if domain:
                domains.add(domain)
    source_type = str(story.get("source_type") or "").lower()
    if "primary" in source_type:
        official = True
    if len(domains) < 2 and not official:
        errors.append("needs two independent source domains, or one official or primary source")
    return list(dict.fromkeys(errors))


def is_high_stakes(story: dict) -> bool:
    blob = " ".join([
        str(story.get("headline") or ""),
        str(story.get("dek") or ""),
        str(story.get("subject") or ""),
        str(story.get("beat") or ""),
        " ".join(story.get("fact_claims") or []),
        str(story.get("_body") or ""),
    ])
    return bool(HIGH_STAKES.search(blob))


def fear_test(story: dict) -> dict:
    """Five-question fear test. Returns pass/fail plus notes."""
    body = str(story.get("_body") or "")
    notes = []
    ok = True
    if not (story.get("original_source_urls") or []):
        ok = False
        notes.append("No original source for what actually happened.")
    if not story.get("why_it_matters"):
        ok = False
        notes.append("Consequence is not explained.")
    if not story.get("who_benefits") and not story.get("who_bears_risk"):
        notes.append("Counterweight is thin.")
    if not story.get("takeaway"):
        ok = False
        notes.append("No proportionate action.")
    if not story.get("what_is_unknown"):
        ok = False
        notes.append("No statement of what would change our mind.")
    blob = (str(story.get("headline") or "") + " " + body).lower()
    for phrase in BANNED:
        if phrase in blob:
            ok = False
            notes.append(f"Banned framing: {phrase}")
    if "what we don't know" not in body.lower() and "what we do not know" not in body.lower():
        if not story.get("what_is_unknown"):
            ok = False
            notes.append("Uncertainty is not visible.")
    return {"ok": ok, "notes": notes}


def story_url(story: dict) -> str:
    return f"/stories/{story['canonical_slug']}/"


def load_corrections(story_id: str) -> list[dict]:
    path = CORRECTIONS / f"{story_id}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("corrections") or []
    return data if isinstance(data, list) else []


def all_corrections() -> list[dict]:
    rows = []
    if not CORRECTIONS.exists():
        return rows
    for path in sorted(CORRECTIONS.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("corrections") if isinstance(data, dict) else data
        story_id = data.get("story_id") if isinstance(data, dict) else path.stem
        for item in items or []:
            row = dict(item)
            row["story_id"] = story_id
            rows.append(row)
    rows.sort(key=lambda r: str(r.get("at") or ""), reverse=True)
    return rows
