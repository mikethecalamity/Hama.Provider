# Title search

Code: `title_search.py`.

## Load the AniDB titles once, ready to search (decided 2026-12-26)

When the AniDB title file is loaded or refreshed, build from it:

- a list of every title, already cleaned (see below), for searching by name
- a lookup from AniDB ID to that anime's titles

Never search or clean the title file itself during a request.

**Why:** the original Hama lowercases all the titles again on every search (`AniDB.Search` in `Contents/Code/AniDB.py`).

## How a name is matched

- Names and titles are cleaned the same way before comparing: no case, accents, punctuation or bracketed parts. Folder names can't hold all
  of a title's punctuation, and AniDB writes apostrophes as backticks.
- 100 is the same text, 99 the same once cleaned, and anything else is at most 98. So "K-On!!" finds K-On!! before K-On!.
- A year at the end of the name is ignored when no title contains the name with it.
- Titles containing the whole name are ranked by similarity. Without a cleaned match, so are titles containing any one of its longer words (any word, if none is long).
- Each anime appears once. On equal scores, main titles come first, then official ones.
- Names over 500 characters return nothing, because comparing them takes seconds. The longest AniDB title is 228.
- Results have no minimum score: a show that isn't on AniDB can still return weak matches, so the caller decides what is good enough.

## Measured against the original Hama

Same 25 randomly picked anime for each row, on 102,375 titles. Hama's search code was run on Python 3 outside Plex.

| Name searched                  | Right first: Hama | Right first: ours | Median: Hama | Median: ours |
| ------------------------------ | ----------------- | ----------------- | ------------ | ------------ |
| Exact title                    | 25                | 25                | 130 ms       | 9 ms         |
| Without forbidden characters   | 25                | 25                | 201 ms       | 11 ms        |
| The same, with a year added    | 24                | 25                | 599 ms       | 21 ms        |
| The same, one character missing | 17               | 19                | 457 ms       | 41 ms        |

The slowest of our searches took about 0.5 s, against 1.9 s for Hama. Loading takes about 1 s and 44 MB. Waiting on AniDB, TheTVDB and TMDB
is separate and wasn't measured.
