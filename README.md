# Sugi Productions

The home of the Sugi videos, and the sister of [SugiGames](https://github.com/net13200/SugiGames): the same 杉 (cedar) mark, at the cinema.

## The portal
A static site with no build step: `index.html`, `style.css`, `intro.js` (the logo film on the first visit), `site.js` (posters, player, sharing). Open it through a server, for example `npx http-server -c-1 .`.

The header is the last frame of the logo film (`hero.webp`, `hero-tall.webp`), so the film dissolves into it. Each poster is a pencil drawing that turns to colour when it comes into view.

Every push to `main` is published to https://net13200.github.io/Sugi-Productions/ by `.github/workflows/pages.yml`. A new folder that the site needs has to be added to its "Collect the site" step.

### Add a video
1. Make its posters: `python3 tools/poster.py VIDEO SECOND NAME`.
2. Copy an `<article class="film">` in `index.html` and change its id, `data-video`, poster names, length and text. Use `film--wide` for landscape and `film--tall` for portrait, and give it a `--glow` in `style.css`. `data-video-tall` is an optional portrait version for phones.

The id is also the link to the film: `#sugigames-trailer` opens the page with that film. Videos that already live in SugiGames are played from there, so the portal always shows their latest version; its posters do not follow by themselves.

Write its narrator in the list below.

### Narrators
Every video has a different narrator. Pick one that is not in this list yet.

| Video | Narrator |
| --- | --- |
| Dragon's Dungeon in 7 steps | not recorded |
| How to make child-friendly apps | **Michael**, American male: voice `am_michael` of [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), speed 0.98, played 1.25 times faster at the same pitch |

## How to make child-friendly apps
`videos/child-friendly-apps.mp4` (1080x1920) is generated from code in `films/child-apps/`; `build.sh` makes all of it.

- `script.json`: the words, the pauses, the voice, and how many bars of music each scene lasts (1.875 s a bar), so that scenes change on the beat. `pace` plays the whole film faster (1.25 now): all other times are written for pace 1. `voice.py` speaks it and writes the timeline.
- `prep.py` makes copies of the apps with English on the screen, and `rec.cjs` films them frame by frame, playing the steps in `clips.cjs`. It reports any Hebrew it sees.
- `cuts.json`: which clip plays when. `film.html` draws the film at any moment (the prompts are in `PILLS`), `render.cjs` turns it into video (`node render.cjs still 12.5` for one picture), `score.py` is the music, one theme that changes with every step (FluidR3 GM samples, MIT licence, played by FluidSynth), and `music.py` adds the sounds and mixes. Times in `cuts.json`, `PILLS` and the sounds are in seconds of their scene, so check a scene after changing its words.

## The logo film
`videos/logo-landscape.mp4` (1920x1080) and `videos/logo-portrait.mp4` (1080x1920), 15 seconds with sound, each with a `-poster.jpg` of its last frame and a lighter `-web.mp4` (two thirds of the size) that the portal plays.

It is the start of a journey. A pencil draws the mark on a storyboard, over a far horn call. The pages begin to turn: living sketches, then finished scenes, one on every beat. The camera pulls back, and the scenes turn out to be playing inside the letters of SUGI. The letters become copper, the seven strokes of 杉 paint themselves in writing order, one bell each, and PRODUCTIONS turns in like pages. The whole orchestra takes up the call, the sky warms to a sunrise, and pages folded into birds fly off towards the light.

It is generated from code in `logo/`:

- `plan.json`: the moments (in seconds), when pages land (`land`: from, every) and the pages, each `[video in SugiGames/videos, second]`; `trailer` picks the trailer of the right shape. There must be as many pages as the film turns to; the build says so if not.
- `pages.py` cuts the pages (short clips) and draws the pencil versions. `timing.js` works out the turns. `logo.js` (Three.js) draws the picture. `sound.py` plays the score (in four, 0.5 s a beat: the pull back, the strokes and the hit fall on bars) and the paper sounds.
- `python3 build.py` renders both films; `--stills 2.4,6.9` makes only pictures of those moments; `--sound` redoes only the sound. What it needs is at the top of `build.py`.
