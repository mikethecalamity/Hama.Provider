"""Match a show's name to an AniDB ID. Design: docs/spec/title-search.md"""
import re
import unicodedata
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from typing import NamedTuple

LANG = "{http://www.w3.org/XML/1998/namespace}lang"
MAX_NAME = 500  # Longer names take seconds to compare; the longest AniDB title is 228
TYPE_ORDER = {"main": 0, "official": 1}


class Title(NamedTuple):
    aid: str
    text: str
    type: str
    lang: str
    clean: str


class Match(NamedTuple):
    score: int  # 0-100: 100 is the same text, 99 the same apart from punctuation, accents and brackets
    aid: str
    title: str


def clean(text):
    """Reduce a title to what survives in a folder name: no case, accents, punctuation or (bracketed) parts."""
    text = unicodedata.normalize("NFKD", text.casefold())
    # Not every combining mark: Japanese voicing marks change the word
    text = unicodedata.normalize("NFC", re.sub("[\u0300-\u036f]", "", text))
    unbracketed = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", text)
    text = unbracketed if re.search(r"\w", unbracketed) else text
    # \u0900-\u0eff: Thai and Indic vowel signs are part of the word, but \w leaves them out
    return " ".join(re.sub(r"[^\w\u0900-\u0eff]|_", " ", re.sub("['`’]", "", text)).split())


class TitleIndex:
    """AniDB's anime-titles.xml, prepared for searching. To refresh, build a new one and replace the old."""

    def __init__(self, source):
        self.by_aid = {}
        for _, element in ET.iterparse(source):
            if element.tag == "anime":
                aid = element.get("aid", "")
                if aid.isdecimal():
                    self.by_aid.setdefault(aid, []).extend(
                        Title(aid, t.text, t.get("type"), t.get(LANG), clean(t.text)) for t in element.iterfind("title") if t.text
                    )
                element.clear()
        self.titles = [title for titles in self.by_aid.values() for title in titles]
        if not self.titles:
            raise ValueError("no titles in the AniDB title file")

    def search(self, name, limit=10):
        """The best matches, best first, one per anime."""
        if len(name) > MAX_NAME:
            return []
        wanted = clean(name)
        if not wanted:
            return []
        found = [t for t in self.titles if wanted in t.clean]
        if not found and (yearless := re.sub(r" (19|20)\d\d$", "", wanted)) != wanted:
            wanted = yearless  # a folder's "Show 2016", when no title has that year in it
            found = [t for t in self.titles if wanted in t.clean]
        if not any(t.clean == wanted for t in found):
            words = [w for w in wanted.split() if len(w) > 3 and not w.isdigit()] or wanted.split()
            has_word = re.compile("|".join(map(re.escape, words))).search
            found = [t for t in self.titles if has_word(t.clean)]

        matcher = SequenceMatcher(None, b=wanted, autojunk=False)

        def score(title):
            if title.clean == wanted:
                return 100 if title.text.casefold() == name.strip().casefold() else 99
            matcher.set_seq1(title.clean)
            return min(98, int(100 * matcher.ratio()))

        best = {}
        for title in found:
            rank = (-score(title), TYPE_ORDER.get(title.type, 2), int(title.aid))
            if title.aid not in best or rank < best[title.aid][0]:
                best[title.aid] = (rank, title)
        return [Match(-rank[0], title.aid, title.text) for rank, title in sorted(best.values())[:limit]]
