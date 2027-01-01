"""Cuts the flipbook pages out of the SugiGames videos: short moving clips, the first ones as pencil on paper."""
import shutil, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
SIZE = {'l': (1280, 720), 'p': (720, 1280)}

def grab(videos, name, sec, n, fps, o):
    """n frames from this second on, cut to the shape of the film."""
    f = videos / (f"trailer-{'portrait' if o == 'p' else 'landscape'}.mp4" if name == 'trailer' else f'{name}.mp4'); w, h = SIZE[o]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(sec), '-i', f, '-vf', f'fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)/2:(ih-oh)*.42', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    out = [Image.fromarray(x) for x in np.frombuffer(raw, 'u1').reshape(-1, h, w, 3)]; assert len(out) == n, f'{name} ends {n - len(out)} frames too early; start it sooner than second {sec}'; return out

def even(clip):
    """Brings every page to a similar brightness, so that turning them fast does not strobe. One curve for the whole clip."""
    m = (np.asarray(clip[len(clip) // 2], float) / 255 @ [.2126, .7152, .0722]).mean(); g = np.clip(np.log(.43) / np.log(np.clip(m, .05, .95)), .62, 1.9)
    curve = [round(255 * (x / 255) ** g) for x in range(256)] * 3; return [ImageEnhance.Color(im.point(curve)).enhance(1.15) for im in clip]

def paper(w, h, seed=3):
    r = np.random.default_rng(seed); n = Image.fromarray((r.random((h, w)) * 255).astype('uint8'))
    return .5 * (np.asarray(n.filter(ImageFilter.GaussianBlur(1.2)), float) / 255 - .5) + 2 * (np.asarray(n.filter(ImageFilter.GaussianBlur(14)), float) / 255 - .5)

def ink(shade, w, h):
    tooth = paper(w, h); s = np.clip(shade * (1 + 1.3 * tooth), 0, 1)[..., None]
    return Image.fromarray((np.clip(np.array([.972, .925, .84]) * (1 - s) + np.array([.17, .13, .27]) * s + .05 * tooth[..., None], 0, 1) * 255).astype('uint8'))

def sketch(im):
    w, h = im.size; g = im.convert('L'); a = np.asarray(g, float)
    lines = 0
    for r, k in ((2.2, 1.0), (7, .7)):  # colour dodge: what is darker than its surroundings becomes a pencil line
        b = np.asarray(g.filter(ImageFilter.GaussianBlur(r)), float); lines = np.maximum(lines, k * np.clip((1 - a / (b + 1)) * 5.5 - .12, 0, 1))
    y, x = np.mgrid[:h, :w]; dark = np.clip(.62 - np.asarray(g.filter(ImageFilter.GaussianBlur(5)), float) / 255, 0, 1)
    hatch = (np.sin((x + y + 5 * np.sin(y / 60)) * .62) > .25) * dark * .75  # diagonal shading in the dark parts
    return ink(np.clip(lines + hatch, 0, .92), w, h)

def one(job):
    videos, out, o, k, name, sec, n, drawn = job; d = out / str(k); d.mkdir(parents=True)
    clip = [sketch(im) for im in grab(videos, name, sec, n, 10, o)] if drawn else even(grab(videos, name, sec, n, 30, o))
    for i, im in enumerate(clip): im.save(d / f'{i}.jpg', quality=91)

def pages(plan, shows, videos, out, o):
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); S = plan['sketches']; todo = S + plan['frames']
    assert len(todo) == len(shows) - 1, f'the film turns to {len(shows) - 1} pages, plan.json lists {len(todo)}'
    jobs = [(videos, out, o, k + 1, n, s, int((b - a) * (10 if k < len(S) else 30)) + 2, k < len(S)) for k, ((n, s), (a, b)) in enumerate(zip(todo, shows[1:]))]
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, jobs))
    w, h = SIZE[o]; ink(np.zeros((h, w)), w, h).save(out / 'paper.jpg', quality=92)
