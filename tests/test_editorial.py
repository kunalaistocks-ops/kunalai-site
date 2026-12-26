"""The editorial rules, one test for each promise the site makes. Run: python3 -m unittest discover -s tests"""
import datetime as dt
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import edition  # noqa: E402
import editorial as ed  # noqa: E402

NOW = dt.datetime(2026, 12, 26, 8, tzinfo=ed.IST)
it = lambda t, h=0, s="": {"title": t, "when": NOW - dt.timedelta(hours=h), "summary": s}


class Clustering(unittest.TestCase):
    def groups(self, *titles):
        return [[x["title"] for x in g] for g in ed.cluster([x if isinstance(x, dict) else it(x) for x in titles])]

    def test_three_reports_of_one_event_make_one_card(self):
        g = self.groups("Straive files draft papers for Rs 3,000 crore IPO", "EQT-backed Straive files for Rs 3,000 crore IPO with Sebi",
                        "AI services firm Straive files draft papers for IPO", "Zomato launches a new subscription plan for offices")
        self.assertEqual(sorted(map(len, g)), [1, 3])

    def test_same_topic_different_event_stays_apart(self):
        g = self.groups("OpenAI hires a new finance chief from a bank", "OpenAI opens an office in Mumbai", "Infosys wins a contract from a German carmaker")
        self.assertEqual(len(g), 3)

    def test_older_than_72_hours_is_a_new_event(self):
        a, b = it("Straive files draft papers for Rs 3,000 crore IPO"), it("Straive files draft papers for Rs 3,000 crore IPO", 80)
        self.assertEqual(len(ed.cluster([a, b])), 2)

    def test_source_count_is_publishers_not_links(self):
        s = [{"publisher": "Mint", "url": "https://a"}, {"publisher": "Mint", "url": "https://b"}, {"publisher": "PTI", "url": "https://c"}]
        self.assertEqual(ed.sources_label(s), "2 sources")
        self.assertEqual(ed.sources_label(s[:2]), "1 source")


class HowMade(unittest.TestCase):
    def test_line_never_claims_a_review_that_did_not_happen(self):
        for label in ed.LABELS:
            line = ed.how_made({"label": label})
            for claim in ("Reviewed before", "Picked and edited", "Status reviewed by", "Timecodes checked against", "Written by Kunal"):
                self.assertNotIn(claim, line, label)

    def test_headline_only_is_said_out_loud(self):
        self.assertIn("full article was not read", ed.how_made({"label": "Brief", "sources_read": False}))

    def test_contract_wording_when_true(self):
        self.assertEqual(ed.how_made({"label": "Brief", "rules_passed": True}), "Automated summary of the linked source. Checked by rules.")
        self.assertEqual(ed.how_made({"label": "The Daily One", "approver": "k"}), "Picked and edited by Kunal Mukherjee. Summary drafted with AI from the linked sources.")


class Rules(unittest.TestCase):
    base = {"headline": "Example Bank raises its limit to Rs 500", "summary": "It is Rs 500.", "source_list": [{"publisher": "P", "url": "https://example.com"}]}

    def test_clean_item_passes(self):
        self.assertEqual(ed.rule_checks(self.base, "The limit is now Rs 500"), [])

    def test_each_rule_catches_its_mistake(self):
        cases = {"dash": {"summary": "A dash \u2014 here"}, "excluded_employer": {"summary": "By " + "Imagi" + "Nxt"}, "no_source_link": {"source_list": []}, "label_headline": {"headline": "AI job news"}}
        for rule, change in cases.items():
            self.assertIn(rule, ed.rule_checks({**self.base, **change}), rule)

    def test_number_that_is_not_in_the_source(self):
        self.assertIn("number_without_source", ed.rule_checks(self.base, "The limit is now Rs 700"))


class Frozen(unittest.TestCase):
    def entry(self, words="It will happen by 2027"):
        o = {"speaker": "A", "exact_words": words, "deadline": "2027-12-31"}
        return {"tracker_id": "SH-901", "original": o, "original_hash": ed.frozen_hash(o)}

    def test_original_cannot_be_edited(self):
        ledger = ed.check_frozen([self.entry()], {})
        with self.assertRaises(ed.FrozenError):
            ed.check_frozen([self.entry("It might happen by 2027")], ledger)

    def test_published_prediction_cannot_vanish(self):
        with self.assertRaises(ed.FrozenError):
            ed.check_frozen([], ed.check_frozen([self.entry()], {}))

    def test_status_may_change(self):
        ledger = ed.check_frozen([self.entry()], {})
        self.assertEqual(ed.check_frozen([{**self.entry(), "status": "Happened"}], ledger), ledger)


class RobotBriefs(unittest.TestCase):
    news = [{"title": "Example Bank raises alert limit to Rs 500", "source": "Example Publisher", "link": "https://example.com/1", "when": NOW, "summary": "Example Bank will raise its alert limit to Rs 500 from January. " * 4}]
    good = {"items": [1], "headline": "Example Bank raises its alert limit to Rs 500 from January", "section": "Money", "summary": "The limit is Rs 500.", "what_it_changes": "Switch on app alerts."}

    def test_brief_with_an_invented_number_is_dropped(self):
        out, dropped = edition.robot_briefs(self.news, lambda *a: {"briefs": [{**self.good, "summary": "The limit is Rs 900."}]}, 12, NOW)
        self.assertEqual((len(out), len(dropped)), (0, 1))

    def test_good_brief_passes_and_no_item_is_used_twice(self):
        out, _ = edition.robot_briefs(self.news, lambda *a: {"briefs": [self.good, self.good]}, 12, NOW)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0]["rules_passed"])

    def test_headline_without_text_is_not_enough(self):
        out, _ = edition.robot_briefs([{**self.news[0], "summary": ""}], lambda *a: {"briefs": [self.good]}, 12, NOW)
        self.assertEqual(out, [])


if __name__ == "__main__":
    unittest.main()
