# CLAUDE.md – Sugi Productions

Portal for the user's videos, sister site of SugiGames (look there for its style and conventions). See README.md for the logo film.

- Adding a video: see "Add a video" in README.md.
- Every video gets a different narrator; write it in the "Narrators" list in README.md.
- `intro.js`: raise the number in `KEY` after a new logo film, and make `hero*.webp` and `share.jpg` again from its last frame.
- Look: deep plum background, copper `#d98a4e`, leaf `#35c46f`, cream `#fff1d8`, Baloo 2. The mark is 杉.
- The logo film is generated: change `logo/` and run `python3 logo/build.py`, never edit `videos/logo-*` by hand. Check `--stills` first.
- The flipbook pages are evened out in brightness (`even` in `pages.py`) and turn at most four times a second, so that the whole picture does not pulse. Keep that. Parts of it still flicker faster than 3 times a second from about 2.5 s to 7 s, so any page that plays the film by itself must skip it for `prefers-reduced-motion` (show the poster) and offer a Skip button.
