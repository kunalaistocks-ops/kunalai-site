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


def copy():
    d = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT, d / "s", ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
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
        cls.new = ["index.html", "today.html", "next-24-months.html", "standards.html", "conversations.html", "about/index.html", "404.html", *cls.stories]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.site.parent)

    def test_home_order_and_volume(self):
        h = self.read("index.html")
        marks = ["A changing world. A better informed you.", 'class="x-one"', 'class="x-fil"', "Worth knowing today", 'id="svh-h"', 'id="br-h"', "WHAT THE AI!?", 'id="key-developments"', 'id="to-h"', "<footer"]
        at = [h.index(m) for m in marks]
        self.assertEqual(at, sorted(at))
        self.assertEqual((h.count('class="x-st"'), h.count("x-br")), (6, 12))
        self.assertNotIn("A changing world. A better informed you. Know what matters", h)

    def test_every_card_has_label_and_source_count(self):
        h = self.read("index.html")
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
            self.assertIn('href="/standards.html#corrections"', foot, p)
        self.assertIn('href="/standards.html"', self.read("about/index.html").split("<footer")[0])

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
            x["approver"], x["status"] = "k", "approved"
        for x in f["tracker"] + f["conversations"]:
            x["approved"] = True
        return f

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
        self.assertIn("Example Labs", home)
        self.assertNotIn("Waiting for Kunal", home)
        self.assertNotIn("noindex", home)
        old = [p for p in (self.site / "stories").glob("*.html") if "Example Labs" in p.read_text(encoding="utf-8")]
        self.assertTrue(old)
        g = self.real()
        g["edition_date"] = "2026-01-16"
        for i, x in enumerate([g["daily_one"], *g["stories"], *g["briefs"]]):
            x["headline"] = f"Day two item {i} is about something else entirely"
            x["event_id"] = f"EV-{i:010x}"
        build(self.site, g, False)
        self.assertTrue(all(p.exists() for p in old))
        self.assertTrue((self.site / "today/2026-01-15.html").exists())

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
        self.assertIn("changed after publication", build(self.site, f, False))
        self.assertNotIn("Something softer", (self.site / "next-24-months.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
