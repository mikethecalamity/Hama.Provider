import io
import unittest

from title_search import TitleIndex, clean

XML = """<?xml version="1.0" encoding="UTF-8"?>
<animetitles>
  <anime aid="6257"><title type="main" xml:lang="x-jat">K-On!</title></anime>
  <anime aid="7307"><title type="main" xml:lang="x-jat">K-On!!</title></anime>
  <anime aid="1218">
    <title type="main" xml:lang="x-jat">Howl no Ugoku Shiro</title>
    <title type="official" xml:lang="en">Howl`s Moving Castle</title>
  </anime>
  <anime aid="17617">
    <title type="short" xml:lang="en">Frieren</title>
    <title type="main" xml:lang="x-jat">Sousou no Frieren</title>
    <title type="official" xml:lang="ja">葬送のフリーレン</title>
    <title type="official" xml:lang="fr">Frieren : Après l'aventure</title>
  </anime>
  <anime aid="2400"><title type="main" xml:lang="x-jat">Gantz</title></anime>
  <anime aid="11778"><title type="main" xml:lang="x-jat">Gantz:O</title></anime>
  <anime aid="30"><title type="syn" xml:lang="en">Twin</title></anime>
  <anime aid="40"><title type="main" xml:lang="en">Twin</title></anime>
  <anime><title type="main" xml:lang="en">Twin</title></anime>
  <anime aid="60"><title type="main" xml:lang="x-jat">Split</title></anime>
  <anime aid="60"><title type="official" xml:lang="th">ปัญญา</title></anime>
  <anime aid="50"><title type="main" xml:lang="en">Space 1999</title></anime>
</animetitles>"""


class TestTitleIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = TitleIndex(io.BytesIO(XML.encode()))

    def top(self, name):
        return self.index.search(name)[0][:2]

    def test_same_text_beats_same_words(self):
        self.assertEqual(self.top("K-On!!"), (100, "7307"))
        self.assertEqual(self.top("k-on!"), (100, "6257"))

    def test_folder_names(self):
        for name, aid in (
            ("Howl's Moving Castle", "1218"),
            ("Howls.Moving.Castle", "1218"),
            ("Frieren Apres laventure", "17617"),
            ("Sousou no Frieren [1080p] (2023)", "17617"),
            ("葬送のフリーレン 2023", "17617"),
            ("Gantz 2016", "2400"),
            ("Gantz O", "11778"),
        ):
            with self.subTest(name):
                self.assertEqual(self.top(name), (99, aid))

    def test_year_in_the_title_is_kept(self):
        self.assertEqual(self.top("Space 1999"), (100, "50"))

    def test_close_name_matches_below_an_exact_one(self):
        score, aid = self.top("Sosou no Frieren")
        self.assertEqual(aid, "17617")
        self.assertTrue(80 < score < 99)

    def test_one_result_per_anime_main_title_first(self):
        self.assertEqual([m.aid for m in self.index.search("Twin")], ["40", "30"])
        self.assertEqual(len(self.index.search("Frieren")), 1)

    def test_limit(self):
        self.assertEqual([m.aid for m in self.index.search("Twin", limit=1)], ["40"])

    def test_vowel_signs_stay_in_the_word(self):
        self.assertEqual(clean("ปัญญา!"), "ปัญญา")

    def test_repeated_anime_keeps_all_titles(self):
        self.assertEqual([t.text for t in self.index.by_aid["60"]], ["Split", "ปัญญา"])

    def test_nothing_to_match(self):
        for name in ("", "?!", "Breaking Bad", "Gantz " * 100):
            self.assertEqual(self.index.search(name), [])

    def test_titles_by_anidb_id(self):
        self.assertEqual([(t.text, t.type, t.lang) for t in self.index.by_aid["2400"]], [("Gantz", "main", "x-jat")])

    def test_file_without_titles_is_refused(self):
        with self.assertRaises(ValueError):
            TitleIndex(io.BytesIO(b"<error>Banned</error>"))


if __name__ == "__main__":
    unittest.main()
