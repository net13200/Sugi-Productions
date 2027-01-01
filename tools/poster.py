#!/usr/bin/env python3
"""Makes the two posters of a video: a colour frame and its pencil drawing.
  python3 tools/poster.py VIDEO SECOND NAME      -> posters/NAME.webp, posters/NAME-sketch.webp
Needs ffmpeg and python3 with numpy pillow."""
import io, subprocess, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / 'logo'))
import pages
video, second, name = sys.argv[1:]
im = Image.open(io.BytesIO(subprocess.run(['ffmpeg', '-v', 'error', '-ss', second, '-i', video, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], check=True, capture_output=True).stdout)).convert('RGB')
(ROOT / 'posters').mkdir(exist_ok=True)
im.save(ROOT / 'posters' / f'{name}.webp', quality=84); pages.sketch(im).save(ROOT / 'posters' / f'{name}-sketch.webp', quality=72)
print(name, *im.size)
