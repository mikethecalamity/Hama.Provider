# Title search

## Load the AniDB titles once, ready to search (decided 2026-12-26)

When the AniDB title file is loaded or refreshed, build from it:

- a list of every title, already lowercased, for searching by name
- a lookup from AniDB ID to that anime's titles

Never search or lowercase the title file itself during a request.

**Why:** the original Hama lowercases all the titles again on every search (`AniDB.Search` in `Contents/Code/AniDB.py`). Searching a
prepared list instead gave identical results for 24 show names, about 10x faster:

| Median time                      | Original Hama | Prepared list |
| -------------------------------- | ------------- | ------------- |
| Search, exact title              | 114 ms        | 10 ms         |
| Search, needs the keyword pass   | 451 ms        | 48 ms         |
| Finding titles by AniDB ID       | 5.4 ms        | 0.008 ms      |

Measured on 102,375 titles, with Hama's search code run on Python 3 outside Plex. Building the list took 0.16 s. Time spent waiting on
AniDB, TheTVDB and TMDB is separate and wasn't measured.
