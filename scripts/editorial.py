#!/usr/bin/env python3
"""Editorial rules for kunalai.in: clustering, labels, how-made lines, rule checks, frozen predictions.

Pure functions, standard library only, no network. Tested by tests/test_editorial.py.
Field names follow the KunalAI data contract v1.0.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import re

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
LABELS = ("Brief", "Story", "The Daily One", "Said vs Happened", "Conversation", "Opinion")
SECTIONS = ("Work", "Business", "Money", "Life and family")
STATUSES = ("Too early to call", "On track", "Happened", "Did not happen by the date", "Cannot be measured")
CLOSED = ("Happened", "Did not happen by the date")
WINDOW_HOURS = 72

# ---------- 1. One event, one card ----------
STOP = set("""a an and are as at be been being but by can could do does for from has have how in into is it its may
more most new no not of off on or over says say said some than that the their them they this to up via was were what
when where which who why will with would your you after before amid even while about across all also among any
year years week day today here heres india indian ai artificial intelligence report reports news 2025 2026 2027
rewind opinion exclusive explained tech technology companies company firm firms people way ways set vs""".split())
SAME = {"govt": "government", "math": "maths", "mathematician": "maths", "mathematical": "maths", "mathematic": "maths",
        "crore": "cr", "jobs": "job", "hirings": "hiring", "hires": "hiring", "hire": "hiring", "layoffs": "layoff",
        "regulate": "law", "regulation": "law", "regulatory": "law", "rule": "law", "laws": "law"}


def _stem(w):
    w = SAME.get(w, w)
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    for end in ("ing", "ed"):
        if len(w) > len(end) + 4 and w.endswith(end):
            w = w[: -len(end)]
    return SAME.get(w, w)


def tokens(title):
    text = (title or "").replace("\u2019", "'").replace("'s", "")
    text = re.sub(r"\bIT\b", "infotech", text)  # the industry, not the pronoun
    text = re.sub(r"(?<=\d)[.,](?=\d)", "", text)
    out = set()
    for w in re.findall(r"[A-Za-z0-9]+", text):
        low = w.lower()
        if low in STOP or (len(low) < 3 and not low.isdigit()):
            continue
        out.add(_stem(low))
    return out


def names(title):
    """Capitalised words and numbers: the actors and figures that make an event specific."""
    text = re.sub(r"(?<=\d)[.,](?=\d)", "", (title or "").replace("\u2019s", "").replace("'s", ""))
    words = re.findall(r"[A-Za-z0-9]+", text)
    # A headline in Title Case says nothing about names, so fall back to numbers and acronyms.
    caps = [w for w in words if w[0].isupper()]
    title_case = len(caps) > 0.7 * max(1, len([w for w in words if w[0].isalpha()]))
    got = {w for i, w in enumerate(words) if (w.isdigit() and len(w) > 1) or (len(w) > 1 and w.isupper())
           or (w[0].isupper() and i > 0 and not title_case)}
    return {_stem(w.lower()) for w in got if w.lower() not in STOP}


def _hours(a, b):
    return abs((a - b).total_seconds()) / 3600 if a and b else 0


def _when(item):
    w = item.get("when") or item.get("published_at")
    if isinstance(w, str):
        try:
            w = dt.datetime.fromisoformat(w)
        except ValueError:
            return None
    if isinstance(w, dt.datetime) and w.tzinfo is None:
        w = w.replace(tzinfo=IST)
    return w if isinstance(w, dt.datetime) else None


def _overlap(ta, tb, idf):
    both = ta & tb
    wt = lambda s: sum(idf.get(t, 1.0) for t in s)
    return both, wt(both) / max(0.01, min(wt(ta), wt(tb))), wt(both) / max(0.01, wt(ta | tb))


def same_event(a, b, idf):
    """Same thing, same actor, within 72 hours. Compares headlines, then headlines with their feed summaries."""
    if _hours(_when(a), _when(b)) > WINDOW_HOURS:
        return False
    both, contain, jac = _overlap(tokens(a["title"]), tokens(b["title"]), idf)
    actors = names(a["title"]) & names(b["title"]) & both
    if len(both) >= 2 and (jac >= 0.42 or contain >= 0.72):
        return True
    if actors and len(both) >= 3 and contain >= 0.40:
        return True
    if not (a.get("summary") and b.get("summary")):
        return False
    both, contain, jac = _overlap(tokens(a["title"] + " " + a["summary"]), tokens(b["title"] + " " + b["summary"]), idf)
    return len(both) >= 3 and (jac >= 0.36 or contain >= 0.60)


def cluster(items):
    """Group items about one event. Returns lists, in the order the events first appear."""
    n = len(items)
    df = {}
    for it in items:
        for t in tokens(it["title"] + " " + (it.get("summary") or "")):
            df[t] = df.get(t, 0) + 1
    idf = {t: math.log((n + 1) / (c + 0.5)) + 0.3 for t, c in df.items()}
    groups = []
    for it in items:
        home = None
        for g in groups:
            # Join only when it matches at least half the group, so a chain of loose links cannot form.
            hits = sum(same_event(it, other, idf) for other in g)
            if hits and hits * 2 >= len(g):
                home = g
                break
        if home is None:
            groups.append([it])
        else:
            home.append(it)
    return groups


def strongest(group):
    """The headline that names most: actors and numbers first, then length up to 110 characters."""
    def score(it):
        t = it["title"]
        return (2 * len(names(t)) + len(tokens(t)), -abs(len(t) - 85))
    return max(group, key=score)


def source_count(source_list):
    """Different publishers, not links."""
    return len({re.sub(r"\W+", "", (s.get("publisher") or "").lower()) for s in source_list if s.get("url")})


def sources_label(source_list):
    n = source_count(source_list)
    return f"{n} source" + ("" if n == 1 else "s")


# ---------- 2. How each item was made ----------
def how_made(item):
    """The line shown to readers. It is built from the record, so it cannot claim a review that did not happen."""
    label = item.get("label")
    approved = bool(item.get("approver") or item.get("approved"))
    read = item.get("sources_read", True)
    if label == "Opinion":
        return "Written by Kunal Mukherjee." if approved else "Draft. Not yet approved by Kunal Mukherjee."
    if label == "The Daily One":
        if approved:
            return "Picked and edited by Kunal Mukherjee. Summary drafted with AI from the linked sources."
        return "Drafted with AI from the linked sources. Not yet picked or edited by Kunal Mukherjee."
    if label == "Story":
        if approved:
            return "Drafted with AI from the linked sources. Reviewed before publishing."
        return "Drafted with AI from the linked sources. Not yet reviewed by a person."
    if label == "Said vs Happened":
        words = "Claim quoted from the linked source." if item.get("words_are") == "quotation" else \
            "Claim in the publisher's words, from the linked source."
        if approved:
            return f"{words} Status reviewed by Kunal on the date shown."
        return f"{words} Status proposed after research. Not yet reviewed by Kunal."
    if label == "Conversation":
        if approved and item.get("timecode_checked"):
            return "Based on the linked episode. Timecodes checked against the original."
        return "Based on the linked episode. Words and times not yet checked against the audio."
    if not read:
        return "Automated summary of the publisher's own short description. The full article was not read."
    if item.get("rules_passed"):
        return "Automated summary of the linked source. Checked by rules."
    return "Automated summary of the linked source."


# ---------- 3. Rule checks ----------
BLOCKED_NAMES = re.compile(r"\bimagi\s?nxt\b|\bimaginatio\s?nxt\b", re.I)
DASHES = re.compile("[\u2013\u2014]")
PARTY = re.compile(r"\b(BJP|Congress party|AAP|Trinamool|Shiv Sena|DMK|election rally|vote bank|protesters?|protest march)\b")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _numbers(text):
    out = set()
    for m in NUM.findall(text or ""):
        v = m.replace(",", "").rstrip(".")
        out.add(v.lstrip("0") or "0")
    return out


def text_of(item):
    parts = [item.get(k) or "" for k in ("headline", "deck", "summary", "what_it_changes", "kunals_take")]
    for b in item.get("body_blocks") or []:
        t = b.get("text")
        parts += t if isinstance(t, list) else [t or ""]
    return " ".join(parts)


def rule_checks(item, source_text=None):
    """Names of the rules this item breaks. An empty list means it passed."""
    text, bad = text_of(item), []
    if BLOCKED_NAMES.search(text):
        bad.append("excluded_employer")
    if DASHES.search(text):
        bad.append("dash")
    if PARTY.search(text):
        bad.append("party_politics")
    if not [s for s in item.get("source_list") or [] if str(s.get("url", "")).startswith("http")]:
        bad.append("no_source_link")
    if source_text is not None:
        extra = _numbers(" ".join([item.get("headline") or "", item.get("summary") or ""])) - _numbers(source_text)
        if extra:
            bad.append("number_without_source")
    if len((item.get("headline") or "").split()) < 5:
        bad.append("label_headline")
    return bad


# ---------- 4. Said vs Happened: the original never changes ----------
def frozen_hash(original):
    return hashlib.sha256(json.dumps(original, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


class FrozenError(ValueError):
    """Someone tried to change a prediction after it was published."""


def check_frozen(entries, ledger):
    """Compare every entry with the first version we published. Returns the ledger with new entries added."""
    out = dict(ledger)
    for e in entries:
        tid, now = e["tracker_id"], frozen_hash(e["original"])
        if e.get("original_hash") and e["original_hash"] != now:
            raise FrozenError(f"{tid}: the original does not match its own fingerprint")
        if tid in out and out[tid] != now:
            raise FrozenError(f"{tid}: the original was changed after publication. Add to its history instead")
        out[tid] = now
    missing = [t for t in ledger if t not in {e["tracker_id"] for e in entries}]
    if missing:
        raise FrozenError("published predictions are missing: " + ", ".join(sorted(missing)))
    return out


# ---------- 5. Dates people read ----------
def parse(value):
    if not value:
        return None
    try:
        d = dt.datetime.fromisoformat(str(value))
    except ValueError:
        return None
    if len(str(value)) > 10:
        return (d if d.tzinfo else d.replace(tzinfo=IST)).astimezone(IST)
    return d


def day(value, short=False):
    d = parse(value)
    if not d:
        return ""
    return f"{d.day} {d.strftime('%b' if short else '%B')} {d.year}"


def clock(value):
    d = parse(value) if len(str(value or "")) > 10 else None
    return f"{d.strftime('%I').lstrip('0')}:{d.strftime('%M %p')} IST" if d else ""
