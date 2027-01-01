# CLAUDE.md – Sugi Productions

Portal for the user's videos, sister site of SugiGames (look there for its style and conventions). See README.md for the logo film.

- Look: deep plum background, copper `#d98a4e`, leaf `#35c46f`, cream `#fff1d8`, Baloo 2. The mark is 杉.
- The logo film is generated: change `logo/` and run `python3 logo/build.py`, never edit `videos/logo-*` by hand. Check `--stills` first.
- The flipbook pages are evened out in brightness (`even` in `pages.py`) and turn at most ten times a second, so that the film does not strobe. Keep that.
