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
C = "https://commons.wikimedia.org/wiki/File:"
def photo(name, page, by, lic, alt, focus="50% 50%"):
    return {"type": "image", "url": f"/tests/fixtures/media/{name}.jpg", "source_url": C + page, "licence": lic, "credit": f"Photo: {by}", "alt": alt, "caption": alt + ". A test photo, not part of this invented story.", "focus": focus}


def video(poster=None):
    return {"type": "embed", "url": "https://www.youtube.com/watch?v=4UTn7oWvSJc", "poster": f"/tests/fixtures/media/{poster}.jpg" if poster else None, "source_url": "https://www.youtube.com/watch?v=4UTn7oWvSJc",
            "licence": "Official embed", "credit": "Sample channel", "title": "A sample official video title of the usual length", "alt": "A sample video", "caption": "A sample line about the video."}


one["media"] = [photo("openai-hq", "1515_Third_Street.jpg", "Coolcaesar", "CC BY 4.0", "A glass office building in San Francisco", "50% 62%"), video("openai-hq")]
six[0]["media"] = [photo("rajya-sabha-chamber", "New_Rajya_Sabha_chamber_in_the_New_Parliament_building.jpg", "Ministry of Parliamentary Affairs", "GODL-India", "An empty chamber with red seats"), {"type": "chart"}]
six[1]["media"], six[1]["steps"] = [{"type": "steps"}], {"title": "What the draft suggests", "items": ["Tell people AI was used", "Explain the decision", "A person reviews it", "Check it is fair", "Let people challenge it"], "note": "Source 1."}
six[2]["figure"] = {"title": "Where the invented money goes", "rows": [{"label": "To the present owner", "value": 3000, "show": "3,000"}, {"label": "To the company", "value": 0, "show": "0"}], "note": "Source 1."}
six[2]["media"] = [{"type": "chart"}, photo("bse", "BSE_building_at_Dalal_Street.JPG", "BSEINDIA", "CC BY-SA 3.0", "The stock exchange tower in Mumbai"), video("bse")]
six[3]["media"] = [photo("sbi-mumbai", "State_Bank_of_India_Corporate_Centre_Mumbai.jpg", "Ganesh Dhamodkar", "CC BY-SA 4.0", "A bank tower in Mumbai", "50% 22%")]
six[4]["media"] = [photo("blackboard", "Tableau_noir_avec_maths_%C3%A0_Thi%C3%A8s_-_01.jpg", "GastelEtzwane", "CC BY-SA 4.0", "A blackboard with equations"), video("blackboard")]
six[5]["media"] = [photo("infosys-pyramid", "Aerial_view_of_the_Glass_Pyramid_at_the_Infosys_Campus.jpg", "Vinu Thomas", "CC BY-SA 2.0", "A glass pyramid on a campus in Bengaluru")]
HB = ["Small fraud victims can claim up to Rs 25,000 from sample banks from next month, once in a lifetime", "A messaging app alert comes from new sample rules and is not proof of a hack", "Example startups raise $184.7 million this week, down 27%, and shopping takes most of it",
      "Sample banks can stop alerts for payments up to Rs 500 from next month", "A sample body proposes limits on AI companions for ages 13 to 15; comments open for a month", "49% of frontline staff say AI added to their workload, a sample survey finds",
      "AI is now about 10% of revenue at two example companies, says one invented analyst", "Sample payment fraud reaches 19.45 lakh cases in eight months, above last year", "Recruiters seek chip and AI talent; one example campus logs 817 offers on day one",
      "AI rollouts are the top risk for sample firms, say 46% of executives", "Example Labs to resume using a test model under tighter limits after a sample review", "A Rs 19,990 invented note taker falters on non-English speech, a sample review finds"]
for b, h in zip(briefs, HB):
    b["headline"] = h
briefs[1]["media"] = [photo("whatsapp", "Whatsapp_texting.jpg", "Helar Lukats", "CC BY-SA 4.0", "Two hands typing on a phone")]
briefs[0]["media"] = [photo("rbi-mumbai", "Mumbai,_reserve_bank_of_india_01.jpg", "Sailko", "CC BY 3.0", "A stone office building on a busy street")]
briefs[3]["media"] = [photo("hdfc-bank-branch", "HDFC_Bank_Enchakkal_branch.jpg", "Athulvis", "CC BY-SA 4.0", "A bank branch with parked scooters")]
briefs[10]["media"] = [photo("pioneer-building", "Pioneer_Building,_San_Francisco_(2019)_-1.jpg", "HaeB", "CC BY-SA 4.0", "A grey wooden office building on a corner")]
briefs[8]["media"] = [photo("iit-kanpur-library", "P.K.kelkar_library_iit_kanpur.jpg", "Lalujbad", "CC BY-SA 3.0", "A library beside a pool")]
briefs[11]["media"] = [video()]
clip = {"type": "video", "url": "/tests/fixtures/media/clip.mp4", "poster": "/tests/fixtures/media/clip.jpg", "source_url": "", "licence": "Made for kunalai.in", "credit": "KunalAI.in", "alt": "A silent sample clip of a growing bar", "caption": "Sample Reel, silent"}
for x in [one, *six, *briefs]:
    x.pop("image", None)
feed = {"contract_version": "1.2", "reels": [clip], "generated_at": T, "edition_date": D, "sample": True, "settings": {"title_line": {"value": "Editor, KunalAI.in"}, "disclosure_text": {"value": "Sample text for tests. The editor writes a newsletter and makes the free tools here. The editor is also building a sample product. The editor has a job outside this site and keeps that company out of the coverage. Nobody pays to be covered here, and anything sponsored is labelled."}},
        "daily_one": one, "stories": six, "briefs": briefs, "tracker": tracker, "conversations": conv, "corrections": fix}
(HERE / "feed.json").write_text(json.dumps(feed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
