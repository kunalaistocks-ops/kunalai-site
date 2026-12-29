"""Builds the whole site in a scratch copy and reads the pages. No network is needed."""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
FEED = json.loads((ROOT / "tests/fixtures/feed.json").read_text(encoding="utf-8"))


def build(where, feed, preview):
    env = {**os.environ, "KUNALAI_PREVIEW": "1" if preview else "0", "https_proxy": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9"}
    for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        env.pop(key, None)
    path = where / "data/site-feed.json"
    path.write_text(json.dumps(feed), encoding="utf-8") if feed else path.unlink(missing_ok=True)
    r = subprocess.run([sys.executable, "scripts/build.py"], cwd=where, env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-3000:]
    return r.stdout + r.stderr


# What a real edition leaves behind. The tests bring their own news, so a copy starts without it, today and after launch.
LEFT_BY_REAL_EDITIONS = ("data/site-feed.json", "data/editions", "data/tracker-ledger.json", "data/slugs.json", "next-24-months.html", "conversations.html", "standards.html")


def copy():
    d = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT, d / "s", ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
    for name in LEFT_BY_REAL_EDITIONS:
        p = d / "s" / name
        shutil.rmtree(p) if p.is_dir() else p.unlink(missing_ok=True)
    return d / "s"


def words(page):
    s = re.sub(r"<(script|style)[\s\S]*?</\1>", "", page)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = copy()
        build(cls.site, FEED, True)
        cls.read = staticmethod(lambda p: (cls.site / p).read_text(encoding="utf-8"))
        cls.stories = [p.relative_to(cls.site).as_posix() for p in (cls.site / "stories").glob("*.html") if "example.com/sample-" in p.read_text(encoding="utf-8")]
        cls.new = ["index.html", "today/index.html", "next-24-months.html", "standards.html", "conversations.html", "about/index.html", "404.html", *cls.stories]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.site.parent)

    def test_small_video_tiles_show_the_number_not_cut_words(self):
        tile = self.read("today/index.html").split("A Rs\u00a019,990")[0].rsplit("<details", 1)[1]
        self.assertIn("19,990", tile)
        self.assertNotIn("ytimg", tile)

    def test_lead_and_first_story_open_with_a_photo(self):
        h = self.read("index.html")
        self.assertIn("<img", h.split('class="hero-cover"')[1].split("hero-stage")[0])
        cards = h.split('<article class="x-st hit')[1:]
        self.assertIn("<img", cards[0].split("</a>")[0])
        self.assertEqual([c.split('data-o="')[1][0] for c in cards], list("12345"))

    def test_home_order_and_volume(self):
        h = self.read("index.html")
        marks = ['class="hero-daily"', "What it changes for you.", 'id="dev-h"', 'id="doors-h"', 'id="about-h"', "<footer"]
        at = [h.index(m) for m in marks]
        self.assertEqual(at, sorted(at))
        self.assertEqual(h.count('<article class="x-st hit'), 5)
        t = self.read("today/index.html")
        self.assertIn("Show all 12 briefs", t)
        self.assertEqual((t.count('<article class="x-st"'), t.count('class="nb x-br"')), (7, 12))

    def test_every_card_has_label_and_source_count(self):
        h = self.read("today/index.html")
        for card in re.findall(r'<article class="x-(?:one|st)"[\s\S]*?</article>', h) + re.findall(r'<details class="nb x-br"[\s\S]*?</details>', h):
            self.assertRegex(card, r"x-chip|The Daily One")
            self.assertRegex(card, r"\b\d+ sources?\b")

    def test_story_shows_dates_how_made_and_all_sources(self):
        self.assertEqual(len(self.stories), 7)
        for p in self.stories:
            s = self.read(p)
            self.assertIn("15 January 2026", s)
            self.assertIn("Updated 6:20 PM IST", s)
            self.assertIn('class="x-how"', s)
            n = int(re.search(r'href="#sources">(\d+) source', s).group(1))
            self.assertEqual(len(re.findall(r'id="source-\d+"', s)), n)
            self.assertIn('<h2>Corrections</h2>', s)

    def test_one_correction_shows_on_story_and_log(self):
        text = "The sample figure was 40 and is now 45."
        self.assertEqual(sum(text in self.read(p) for p in self.stories), 1)
        self.assertIn(text, self.read("standards.html"))

    def test_standards_linked_from_footer_and_about(self):
        for p in self.new:
            foot = self.read(p).split("<footer")[1]
            self.assertIn('href="/standards.html"', foot, p)
        self.assertIn('href="/standards.html"', self.read("about/index.html").split("<footer")[0])

    def test_disclosure_shows_exactly_as_written(self):
        page = html.unescape(self.read("standards.html"))
        self.assertIn(FEED["settings"]["disclosure_text"]["value"], page)
        self.assertNotIn("We take no payment for coverage", page)

    def test_no_view_is_written_for_kunal(self):
        for p in self.stories + ["index.html"]:
            self.assertNotIn("Picked and edited by Kunal", words(self.read(p)))
        self.assertIn("Waiting for Kunal", self.read("index.html"))

    def test_preview_is_kept_out_of_search(self):
        for p in self.new:
            self.assertRegex(self.read(p), r'<meta name="robots" content="noindex')

    def test_no_dash_no_excluded_name_no_dead_link(self):
        for p in self.new:
            s = self.read(p)
            self.assertNotRegex(words(s), "[\u2013\u2014]", p)
            self.assertNotRegex(s, re.compile("imagi" + r"\s?nxt|imaginatio\s?nxt", re.I))
            ids = set(re.findall(r'\sid="([^"]+)"', s))
            for u in {html.unescape(x) for x in re.findall(r'(?:href|src)="([^"]+)"', s)}:
                if re.match(r"https?:|mailto:|data:", u):
                    continue
                path, _, frag = u.partition("#")
                path = path.split("?")[0]
                if not path:
                    self.assertIn(frag, ids | {""}, p)
                    continue
                f = self.site / path.lstrip("/") if path.startswith("/") else (self.site / p).parent / path
                f = f / "index.html" if f.is_dir() else f
                self.assertTrue(f.is_file(), f"{p} links to {u}")
                if frag and f.suffix == ".html":
                    self.assertIn(f'id="{frag}"', f.read_text(encoding="utf-8"), f"{p} links to {u}")

    def test_saved_uses_the_real_label(self):
        ix = json.loads(re.search(r"\[.*\]", self.read("ix.js"), re.S).group(0))
        kinds = {x["t"]: x["k"] for x in ix}
        self.assertEqual(kinds[FEED["daily_one"]["headline"]], "The Daily One")
        self.assertEqual(kinds[FEED["stories"][0]["headline"]], "Story")

    def test_small_wording_and_links(self):
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        import v54_build
        self.assertEqual([v54_build.prompt_for(x) for x in ("HR", "Marketing", None)], ["HR", "marketing", "anyone"])
        self.assertNotIn("..", self.read("for-you.html").split("Read this headline")[1][:400])
        self.assertNotIn("Read the story", self.read("work.html"))

    def test_every_suggested_search_finds_something(self):
        ix = json.loads(self.read("ix.js").split("=", 1)[1].rstrip(";\n"))
        words = re.search(r"const TRY=\[([^]]+)", (ROOT / "v54.js").read_text(encoding="utf-8")).group(1)
        for w in ("interview", "salary", "budget", "children"):
            self.assertTrue(any(w in i["s"] for i in ix), w)
        self.assertGreaterEqual(words.count("'") // 2, 6)

    def test_home_is_light(self):
        h = self.read("index.html")
        files = {u.split("?")[0].lstrip("/") for u in re.findall(r'(?:href|src)="(/[^"]+\.(?:css|js|png|jpg|webp|woff2)[^"]*)"', h)}
        size = len(h.encode()) + sum((self.site / f).stat().st_size for f in files)
        self.assertLess(size, 1_000_000)


class Live(unittest.TestCase):
    def setUp(self):
        self.site = copy()

    def tearDown(self):
        shutil.rmtree(self.site.parent)

    def real(self):
        f = json.loads(json.dumps(FEED))
        f["sample"] = False
        for x in [f["daily_one"], *f["stories"], *f["briefs"]]:
            x["approved"], x["status"] = True, "approved"
        for x in f["tracker"] + f["conversations"] + f["corrections"] + [v for t in f["tracker"] for v in t["evidence"]]:
            x["approved"] = True
        for x in f["conversations"]:
            x["timecode_checked"] = True
        return f

    def page(self, p):
        return (self.site / p).read_text(encoding="utf-8")

    def has(self, text, p):
        self.assertTrue(text in self.page(p), f"{p} should say: {text}")

    def test_nothing_without_a_written_approval_goes_live(self):
        f = self.real()
        del f["daily_one"]["approved"]
        self.assertIn("The Daily One is not approved", build(self.site, f, False))
        f = self.real()
        f["stories"][0]["approved"], f["tracker"][0]["approved"], f["conversations"][0]["timecode_checked"] = False, None, False
        log = build(self.site, f, False)
        self.assertEqual(log.count("not_approved"), 2)
        self.assertFalse(f["stories"][0]["headline"] in self.page("index.html"))
        self.assertFalse("SH-901" in self.page("next-24-months.html"))
        self.assertFalse((self.site / "conversations.html").exists())

    def test_correction_reaches_an_older_story_and_brief(self):
        f = self.real()
        f["corrections"] = []
        build(self.site, f, False)
        g = self.real()
        g["edition_date"] = "2026-01-16"
        old_story, old_brief = f["stories"][0], f["briefs"][0]
        for i, x in enumerate([g["daily_one"], *g["stories"], *g["briefs"]]):
            x.update(headline=f"Day two item {i} is about something else entirely", event_id=f"EV-{i:010x}", story_id=f"KA-2026-0116-{i:02d}")
        g["corrections"] = [{"correction_id": f"CO-20260116-0{i}", "story_id": x["story_id"], "what_changed": f"Fixed line {i}.", "why": "Misread.", "when": "2026-01-16T09:00:00+05:30", "approved": True,
                             **({"corrected": {"headline": "A corrected headline that says the right thing now"}} if i == 0 else {})} for i, x in enumerate([old_story, old_brief])]
        build(self.site, g, False)
        page = next(p for p in (self.site / "stories").glob("sampleland*.html")).read_text(encoding="utf-8")
        self.assertTrue("Fixed line 0." in page and "A corrected headline that says the right thing now" in page)
        self.has("Fixed line 1.", "today/2026-01-15.html")
        self.has("Fixed line 0.", "standards.html")

    def test_changed_headline_keeps_its_address(self):
        build(self.site, self.real(), False)
        before = {p.name for p in (self.site / "stories").glob("*.html")}
        f = self.real()
        f["stories"][0]["headline"] = "A new headline for the same story after an edit"
        build(self.site, f, False)
        self.assertEqual(before, {p.name for p in (self.site / "stories").glob("*.html")})

    def test_one_broken_item_does_not_stop_the_site(self):
        f = self.real()
        f["briefs"][0]["what_it_changes"], f["briefs"][1]["source_list"][0]["url"] = "", "javascript:alert(1)"
        f["stories"][1]["deck"] = "A dash \u2014 here"
        log = build(self.site, f, False)
        self.assertEqual(log.count("left out"), 3)
        self.assertEqual(self.page("today/index.html").count('class="nb x-br"'), 10)
        self.assertFalse("javascript:" in self.page("today/index.html"))

    def test_day_never_carries_more_than_six_stories_and_twelve_briefs(self):
        import edition
        items = [{"headline": f"Item {n}"} for n in range(20)]
        self.assertEqual([x["headline"] for x in edition.within_volume(items, "stories", {})], [f"Item {n}" for n in range(6)])
        self.assertEqual(len(edition.within_volume(items, "briefs", {"site_volume": {"value": {"stories": 6, "briefs": 12}}})), 12)
        self.assertEqual(len(edition.within_volume(items[:3], "briefs", {})), 3)

    def test_prediction_labels_stay_neutral(self):
        import editorial as ed
        self.assertEqual(ed.STATUSES, ("Too early to call", "On track", "Happened", "Did not happen by the date", "Cannot be measured"))

    def test_older_edition_is_not_called_today(self):
        build(self.site, self.real(), False)
        self.has("Latest edition, 15 Jan", "index.html")
        self.assertFalse("Worth knowing today" in self.page("index.html"))
        self.has("Past its date, waiting for a ruling", "next-24-months.html")

    def test_headline_only_pages_are_retired_not_deleted(self):
        name = "stories/old-robot-page.html"
        (self.site / name).write_text('<h1>An old headline</h1><a href="https://example.com/report">Source</a>', encoding="utf-8")
        build(self.site, self.real(), False)
        self.has("we have retired it", name)
        self.has("https://example.com/report", name)
        self.has("noindex", name)
        self.assertFalse(name in self.page("sitemap.xml"))

    def test_sample_feed_never_reaches_the_live_site(self):
        log = build(self.site, FEED, False)
        self.assertIn("marked as a sample", log)
        for p in ("index.html", "today.html", "next-24-months.html", "standards.html"):
            f = self.site / p
            self.assertNotIn("Example Labs", f.read_text(encoding="utf-8") if f.exists() else "", p)

    def test_real_feed_publishes_and_shared_links_survive_the_next_day(self):
        f = self.real()
        build(self.site, f, False)
        home = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertTrue("Example Labs" in home)
        self.assertFalse("Waiting for Kunal" in home or "noindex" in home)
        old = [p for p in (self.site / "stories").glob("*.html") if "Example Labs" in p.read_text(encoding="utf-8")]
        self.assertTrue(old)
        g = self.real()
        g["edition_date"] = "2026-01-16"
        for i, x in enumerate([g["daily_one"], *g["stories"], *g["briefs"]]):
            x["headline"] = f"Day two item {i} is about something else entirely"
            x["event_id"], x["story_id"] = f"EV-{i:010x}", f"KA-2026-0116-{i:02d}"
        build(self.site, g, False)
        self.assertTrue(all(p.exists() for p in old))
        self.assertTrue((self.site / "today/2026-01-15.html").exists())

    def test_predictions_page_has_no_video_when_no_clip_is_approved(self):
        f = self.real()
        f["reels"] = []
        build(self.site, f, False)
        page = self.page("next-24-months.html")
        self.assertNotIn("<video", page)
        self.assertTrue(all(t["tracker_id"] in page for t in f["tracker"]))

    def test_first_real_day_without_predictions_has_no_dead_link(self):
        f = self.real()
        f["tracker"] = f["conversations"] = []
        build(self.site, f, False)
        self.assertTrue((self.site / "next-24-months.html").exists())
        self.assertNotIn("/conversations.html", (self.site / "index.html").read_text(encoding="utf-8"))

    def test_edited_prediction_stops_the_feed(self):
        build(self.site, self.real(), False)
        f = self.real()
        sys.path.insert(0, str(ROOT / "scripts"))
        import editorial as ed
        f["tracker"][0]["original"]["exact_words"] = "Something softer"
        f["tracker"][0]["original_hash"] = ed.frozen_hash(f["tracker"][0]["original"])
        self.assertTrue("changed after publication" in build(self.site, f, False))
        f = self.real()
        f["tracker"][0]["deadline"] = "2031-05-28"
        self.assertTrue("differs from the frozen original" in build(self.site, f, False))
        self.assertNotIn("Something softer", (self.site / "next-24-months.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
