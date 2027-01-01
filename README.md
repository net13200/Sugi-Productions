# Sugi Productions

The home of the Sugi videos, and the sister of [SugiGames](https://github.com/net13200/SugiGames): the same 杉 (cedar) mark, at the cinema.

## The logo film
`videos/logo-landscape.mp4` (1920x1080) and `videos/logo-portrait.mp4` (1080x1920), 15 seconds with sound, each with a `-poster.jpg` of its last frame.

It is the start of a journey. A pencil draws the mark on a storyboard, over a far horn call. The pages begin to turn: living sketches, then finished scenes, one on every beat. The camera pulls back, and the scenes turn out to be playing inside the letters of SUGI. The letters become copper, the seven strokes of 杉 paint themselves in writing order, one bell each, and PRODUCTIONS turns in like pages. The whole orchestra takes up the call, the sky warms to a sunrise, and pages folded into birds fly off towards the light.

It is generated from code in `logo/`:

- `plan.json`: the moments (in seconds), when pages land (`land`: from, every) and the pages, each `[video in SugiGames/videos, second]`; `trailer` picks the trailer of the right shape. There must be as many pages as the film turns to; the build says so if not.
- `pages.py` cuts the pages (short clips) and draws the pencil versions. `timing.js` works out the turns. `logo.js` (Three.js) draws the picture. `sound.py` plays the score (in four, 0.5 s a beat: the pull back, the strokes and the hit fall on bars) and the paper sounds.
- `python3 build.py` renders both films; `--stills 2.4,6.9` makes only pictures of those moments; `--sound` redoes only the sound. What it needs is at the top of `build.py`.
