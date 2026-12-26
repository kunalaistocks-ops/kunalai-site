"""Pictures, video and drawn visuals: what may be shown, and what happens when there is nothing to show."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import media  # noqa: E402

GOOD = {"type": "image", "url": "/tests/fixtures/media/bse.jpg", "source_url": "https://example.com/photo", "licence": "CC BY-SA 3.0", "credit": "Photo: Someone", "alt": "A tower"}


class Rights(unittest.TestCase):
    def test_a_complete_photo_passes(self):
        self.assertEqual(media.problem(GOOD), "")

    def test_each_missing_fact_stops_it(self):
        for change in ({"licence": ""}, {"licence": "All rights reserved"}, {"licence": "CC BY-NC 2.0"}, {"licence": "CC BY-ND 4.0"}, {"licence": "CC BY-NC-SA 4.0"}, {"credit": ""}, {"alt": ""}, {"source_url": ""}, {"type": "hologram"}):
            self.assertTrue(media.problem({**GOOD, **change}), change)

    def test_clip_needs_mp4_and_poster(self):
        clip = {**GOOD, "type": "video", "url": "/a.mp4", "poster": "/a.jpg"}
        self.assertEqual(media.problem(clip), "")
        self.assertTrue(media.problem({**clip, "poster": None}))
        self.assertTrue(media.problem({**clip, "type": "gif", "url": "/a.gif"}))

    def test_only_youtube_is_embedded(self):
        e = {**GOOD, "type": "embed", "licence": "Official embed"}
        self.assertEqual(media.problem({**e, "url": "https://www.youtube.com/watch?v=4UTn7oWvSJc"}), "")
        self.assertTrue(media.problem({**e, "url": "https://example.com/player/4UTn7oWvSJc"}))


class NoPhoto(unittest.TestCase):
    def test_number_comes_from_the_headline(self):
        for h, want in (("Banks can stop alerts for payments up to Rs 500", "500"), ("Startups raise $184.7 million this week", "184.7"), ("49% of staff say AI added to their workload", "49%"),
                        ("Fraud reaches 19.45 lakh cases in eight months", "19.45")):
            self.assertIn(want, str(media.number_in({"headline": h})), h)

    def test_a_year_is_not_a_number_worth_drawing(self):
        self.assertFalse(media.number_in({"headline": "What changes for banks in 2027"}))

    def test_there_is_always_something(self):
        for item in ({"headline": "A plain headline", "section": "Work"}, {"headline": "A plain headline"}):
            self.assertIn("<svg", media.card(media.prepare(dict(item)), "100vw"))


class Search(unittest.TestCase):
    def test_a_result_has_a_photo_or_a_drawing(self):
        self.assertIn("i", media.small({"headline": "A tower", "media": [{**GOOD, "files": [(480, 320, "/media/tower-480.webp")]}]}))
        self.assertIn("<b>500</b>", media.small({"headline": "Alerts for payments up to Rs 500"})["a"])


class Channel(unittest.TestCase):
    def test_feed_gives_shorts_with_clean_titles(self):
        xml = """<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015"><entry><yt:videoId>c40lWMzlsXo</yt:videoId><title>A short #ai #shorts</title>
        <link rel="alternate" href="https://www.youtube.com/shorts/c40lWMzlsXo"/><published>2026-12-26T14:00:00+00:00</published></entry></feed>"""
        got = media.parse_channel(xml)
        self.assertEqual(len(got), 1)
        self.assertIn("c40lWMzlsXo", str(got[0]))
        self.assertNotIn("#", str(got[0].get("title")))


if __name__ == "__main__":
    unittest.main()
