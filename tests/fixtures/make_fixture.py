#!/usr/bin/env python3
"""Writes tests/fixtures/feed.json: invented companies and example.com links, at the lengths real copy has.

It is marked as a sample, so the live build refuses it. Run it again after changing the contract.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import editorial as ed  # noqa: E402

D, T = "2026-01-15", "2026-01-15T08:00:00+05:30"
SEC = ["Work", "Work", "Money", "Business", "Life and family", "Work"]
TAG = {"Work": "careers", "Business": "business", "Money": "money", "Life and family": "family"}
ev = lambda k: "EV-" + hashlib.sha256(k.encode()).hexdigest()[:10]
src = lambda n, k: [{"publisher": f"Example Publisher {i}", "title": f"Sample headline number {i} about {k}", "date": D, "url": f"https://example.com/{k}/{i}"} for i in range(1, n + 1)]
PARA = ("This is sample text, written only to test the layout. The company in this example does not exist, and neither does the number. "
        "It is about as long as a real paragraph, so that line breaks, spacing and page weight behave as they would on the live site.")


def story(n, label, section, headline, take=None):
    k = f"sample-{n}"
    return {"story_id": f"KA-2026-0115-{n:02d}", "event_id": ev(k), "label": label, "status": "checked", "section": section, "headline": headline,
            "deck": "A sample second fact that adds to the headline, at the length a real one would have on this page.",
            "what_it_changes": "Managers: a sample line that says what changes, at the length of a real one, for a named reader.",
            "body_blocks": [{"kind": "what_happened", "text": PARA + "\n\n" + PARA, "source_refs": [1, 2]}, {"kind": "why_it_matters", "text": PARA, "source_refs": [1]},
                            {"kind": "how_it_affects_you", "reader": "Manager", "text": PARA, "source_refs": [2]}, {"kind": "how_it_affects_you", "reader": "Job seeker", "text": PARA, "source_refs": []},
                            {"kind": "what_you_can_do", "text": [PARA[:150], PARA[:120], PARA[:170]], "source_refs": []},
                            {"kind": "give_to_ai", "text": PARA, "source_refs": []}, {"kind": "keep_for_yourself", "text": PARA[:140], "source_refs": []}],
            "source_list": src(5 if n == 1 else 2 + n % 3, k), "published_at": T, "updated_at": "2026-01-15T18:20:00+05:30", "minutes": 3, "approver": None, "kunals_take": take, "image": None,
            "unknowns": "Sample line on what the sources do not say.",
            **({"figure": {"title": "A sample comparison of two invented numbers", "rows": [{"label": "First group", "value": 83100, "show": "83,100"}, {"label": "Second group", "value": 31921, "show": "31,921"}], "note": "Source 1."}} if n == 2 else {})}


HEAD = ["Example Labs is hiring a training head at up to $405,000. It hints at a school for business leaders.",
        "Sampleland has no official count of jobs lost to AI. Ministry cites 1.35 lakh jobs added last year.",
        "Ministry floats notice and human review when AI influences hiring decisions. Comments due in a month",
        "Placeholder Data files for an IPO of up to Rs 3,000 crore, and none of that money goes to the company",
        "Four example banks seek more cyber insurance as AI attacks rise, says a sample report from this week",
        "Schools will need more maths teachers, two professors argue. Fixing the training takes 5 to 10 years",
        "Example Group says AI could enlarge the IT services opportunity, if companies reinvent themselves"]
one = story(1, "The Daily One", "Work", HEAD[0])
six = [story(i + 2, "Story", SEC[i], HEAD[i + 1]) for i in range(6)]
SB = ["Money", "Life and family", "Business", "Money", "Life and family", "Work", "Work", "Money", "Work", "Business", "Business", "Work"]
briefs = [{"story_id": f"KA-2026-0115-{i + 8:02d}", "event_id": ev(f"brief-{i}"), "label": "Brief", "status": "checked", "section": s,
           "headline": f"Sample brief {i + 1}: an invented bank will change its alerts for payments up to Rs 500 from next month",
           "summary": "Two sample sentences sit here, at the length of a real brief. They repeat no real event and no real number, so the page can be tested in public.",
           "what_it_changes": "Shop owners: a sample line of about twenty words that says what to do about it today.", "deck": "", "body_blocks": [],
           "source_list": src(1 + i % 3, f"brief-{i}"), "published_at": T, "updated_at": T, "approver": None, "kunals_take": None, "image": None} for i, s in enumerate(SB)]


def claim(i, said, due, status, quote=True, section="Work"):
    o = {"speaker": f"Sample Speaker {i}", "role": "Chief executive, Example Labs", "exact_words": "Most of the sample tasks in this invented claim will be automated within the next 12 to 18 months",
         "words_are": "quotation" if quote else "paraphrase", "source_name": "Example Publisher", "source_url": f"https://example.com/claim/{i}", "date_said": said,
         "window_text": "The far end of the range is used.", "deadline": due, "how_judged": "A sample test that was written down before the deadline, with a number and a named source.",
         "frozen_at": T, "where": "Sample interview", "context": ""}
    return {"tracker_id": f"SH-{900 + i}", "claim_id": f"CL-{900 + i}", "original": o, "original_hash": ed.frozen_hash(o), "deadline": due, "how_judged": o["how_judged"], "status": status,
            "status_reviewed_on": D, "status_reason": "A sample reason for the present status, in one sentence with one number.", "section": section, "section_tag": TAG[section],
            "change_history": [], "next_review_date": "2026-02-01", "approved": False,
            "evidence": [{"evidence_id": f"E-{i}", "parent_id": f"SH-{900 + i}", "what": "A sample piece of evidence.", "source_url": f"https://example.com/evidence/{i}", "source_name": "Example Publisher", "source_date": D, "added_at": D, "approved": False}]}


tracker = [claim(1, "2025-05-28", "2030-05-28", ed.STATUSES[0], False), claim(2, "2025-08-19", "2026-01-31", ed.STATUSES[1], True, "Business"),
           claim(3, "2025-01-29", "2025-12-31", ed.STATUSES[2], True, "Life and family"), claim(4, "2025-07-23", "2025-12-31", ed.STATUSES[3]), claim(5, "2024-01-20", "2027-12-31", ed.STATUSES[4], True, "Money")]
conv = [{"conversation_id": "sample-1", "show": "The Sample Podcast", "episode_title": "An invented episode about first jobs", "date": D, "url": "https://example.com/episode", "guest_role": "country head, Example Education",
         "claim": {"exact_words": "It is a sample quotation of fifteen words or fewer.", "speaker": "Sample Guest", "timecode": "00:12:30"},
         "evidence_for": [{"point": "A sample survey says one thing.", "url": "https://example.com/for", "source": "Example Institute"}],
         "evidence_against": [{"point": "A sample report says another.", "url": "https://example.com/against", "source": "Example Publisher"}],
         "what_nobody_asked": "If the jobs stay, which sample company hired more this year than last?", "interest": "The guest sells courses.", "approved": False, "timecode_checked": False}]
fix = [{"correction_id": "CO-20260115-01", "story_id": one["story_id"], "what_changed": "The sample figure was 40 and is now 45.", "why": "The source was misread.", "when": "2026-01-15T16:05:00+05:30", "who": "k", "approved": True}]
feed = {"contract_version": "1.0", "generated_at": T, "edition_date": D, "sample": True, "settings": {"title_line": {"value": "Editor, KunalAI.in"}, "disclosure_text": {"value": None}},
        "daily_one": one, "stories": six, "briefs": briefs, "tracker": tracker, "conversations": conv, "corrections": fix}
(HERE / "feed.json").write_text(json.dumps(feed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
