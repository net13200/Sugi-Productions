# Sugi Productions

The home of the Sugi videos, and the sister of [SugiGames](https://github.com/net13200/SugiGames): the same 杉 (cedar) mark, at the cinema.

## The logo film
`videos/logo-landscape.mp4` (1920x1080) and `videos/logo-portrait.mp4` (1080x1920), 10.5 seconds with sound, each with a `-poster.jpg` of its last frame.

A storyboard opens on a pencil sketch of the mark. Its pages turn faster and faster, from sketches to finished frames. The camera pulls back, and the frames turn out to be playing inside the letters of SUGI. The letters become copper, the seven strokes of 杉 paint themselves in writing order, one bell each, and PRODUCTIONS turns in like pages.

It is generated from code in `logo/`:

- `plan.json`: the moments (in seconds) and the flipbook pages, each `[video in SugiGames/videos, second]`; `trailer` picks the trailer of the right shape. The pages run in this order and start again when they run out.
- `pages.py` cuts the pages and draws the pencil versions. `timing.js` decides when each page turns. `logo.js` (Three.js) draws the picture. `sound.py` plays the score (in three, 0.45 s a beat: the pull back, the strokes and the hit in `plan.json` fall on beats) and the paper sounds.
- `python3 build.py` renders both films; `--stills 2.4,6.9` makes only pictures of those moments; `--sound` redoes only the sound. What it needs is at the top of `build.py`.
