import unittest
from youtube_sermons_sync import parse_title, merge

class T(unittest.TestCase):
    def check(self, raw, title, scripture, speaker):
        self.assertEqual(parse_title(raw), {"title": title, "scripture": scripture, "speaker": speaker})
    def test_titles(self):
        self.check("Shine — Part 5 | Baptisms | Josh Nash | The Well Los Osos | December 27, 2026", "Shine — Part 5 · Baptisms", "", "Josh Nash")
        self.check("He's Coming For Me / Isaiah 9 & Luke 1 / Josh Nash / The Well LOS OSOS", "He's Coming For Me", "Isaiah 9 & Luke 1", "Josh Nash")
        self.check("1 Corinthians 14:1-19 / Randy Nash / The Well LOS OSOS", "1 Corinthians 14:1-19", "", "Randy Nash")
        self.check("Psalm 13 / Carol Burch / The Well LOS OSOS", "Psalm 13", "", "Carol Burch")
        self.check("Spiritual Hunger / Psalm 63", "Spiritual Hunger", "Psalm 63", "")
        self.check("Spiritual Hunger", "Spiritual Hunger", "", "")
    def test_merge(self):
        s = lambda i, p: {"id": i, "published": p}
        old = [s("gone", "2026-05"), s("a", "2026-04"), s("old", "2026-01")]
        self.assertEqual([x["id"] for x in merge([s("b", "2026-06"), s("a", "2026-04")], old)], ["b", "a", "old"])
        self.assertEqual(merge([], old), old)

unittest.main()
