"""Cuts the flipbook pages out of the SugiGames videos: colour frames, and pencil-on-paper versions of some of them."""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
SIZE = {'l': (1600, 900), 'p': (900, 1600)}

def grab(videos, name, sec, o):
    f = videos / (f"trailer-{'portrait' if o == 'p' else 'landscape'}.mp4" if name == 'trailer' else f'{name}.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(sec), '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], check=True, capture_output=True).stdout
    import io; im = Image.open(io.BytesIO(raw)).convert('RGB'); w, h = SIZE[o]; k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = (im.width - w) // 2, int((im.height - h) * .42)
    return im.crop((x, y, x + w, y + h))

def even(im):
    """Brings every page to a similar brightness, so that the fast riffle does not strobe."""
    a = np.asarray(im, float) / 255; m = (a @ [.2126, .7152, .0722]).mean(); g = np.log(.43) / np.log(np.clip(m, .05, .95))
    a = a ** np.clip(g, .62, 1.9); l = (a @ [.2126, .7152, .0722])[..., None]
    return Image.fromarray((np.clip(l + (a - l) * 1.15, 0, 1) * 255).astype('uint8'))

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

def pages(plan, videos, out, o):
    out.mkdir(parents=True, exist_ok=True)
    for i, (n, s) in enumerate(plan['sketches']): sketch(grab(videos, n, s, o)).save(out / f's{i}.jpg', quality=92)
    for i, (n, s) in enumerate(plan['frames']): even(grab(videos, n, s, o)).save(out / f'c{i}.jpg', quality=92)
    w, h = SIZE[o]; ink(np.zeros((h, w)), w, h).save(out / 'paper.jpg', quality=92)
