#!/usr/bin/env python3
"""Builds the Sugi Productions logo film from code.

  python3 build.py              both shapes, full quality, into ../videos/
  python3 build.py --stills 2.4,4.9,6.9 [-o l]   only these moments, as pictures in .work/stills/
  python3 build.py --sound      only the sound, joined to the pictures rendered last time

Needs node with playwright + chromium, ffmpeg, python3 with numpy scipy mido pillow fonttools skia-pathops, fluidsynth and fluid-soundfont-gm,
and a checkout of SugiGames next to this repository (or SUGIGAMES=path): the flipbook pages come from its videos.
"""
import argparse, functools, http.server, json, os, re, shutil, subprocess, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pages, sound
HERE = Path(__file__).resolve().parent; REPO = HERE.parent; WORK = HERE / '.work'; GAMES = Path(os.environ.get('SUGIGAMES', REPO.parent / 'SugiGames'))
PLAN = json.loads((HERE / 'plan.json').read_text()); N = round(PLAN['length'] * PLAN['fps']); NAME = {'l': 'landscape', 'p': 'portrait'}
run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)

def prep(shapes):
    WORK.mkdir(exist_ok=True)
    for f in ('index.html', 'logo.js', 'timing.js', 'plan.json', 'render.js'): shutil.copy(HERE / f, WORK / f)
    if not (WORK / 'node_modules/three').exists(): run('npm', 'i', '--no-save', '--silent', '--prefix', '.', 'three@0.170', cwd=WORK)
    if not (WORK / 'baloo.ttf').exists():
        css = urllib.request.urlopen(urllib.request.Request('https://fonts.googleapis.com/css2?family=Baloo+2:wght@800', headers={'User-Agent': 'Mozilla/4.0'})).read().decode()
        raw = WORK / 'raw.ttf'; raw.write_bytes(urllib.request.urlopen(re.search(r'https://[^)]*', css)[0]).read())
        from fontTools.ttLib import TTFont, removeOverlaps  # Baloo's letters are built from overlapping pieces; melt them together
        f = TTFont(raw); c = f.getBestCmap(); removeOverlaps.removeOverlaps(f, [c[ord(x)] for x in 'SUGIPRODCTN']); f.save(WORK / 'baloo.ttf')
    for o in shapes:
        key = WORK / f'pages-{o}.key'; want = json.dumps([PLAN['sketches'], PLAN['frames'], timing('shows')]) + (HERE / 'pages.py').read_text()
        if not key.exists() or key.read_text() != want: pages.pages(PLAN, timing('shows'), GAMES / 'videos', WORK / 'pages' / o, o); key.write_text(want)

def timing(what): return json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import * as T from './timing.js';import fs from 'fs';console.log(JSON.stringify(T.{what}(JSON.parse(fs.readFileSync('plan.json')))))"], cwd=HERE, check=True, capture_output=True, text=True).stdout)

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(WORK))); threading.Thread(target=s.serve_forever, daemon=True).start(); return str(s.server_port)

def main():
    a = argparse.ArgumentParser(); a.add_argument('--stills'); a.add_argument('-o', default='lp'); a.add_argument('--sound', action='store_true'); a.add_argument('--workers', type=int, default=4); a = a.parse_args()
    shapes = [o for o in 'lp' if o in a.o]; prep(shapes); env = {**os.environ, 'PORT': serve()}
    if a.stills: (WORK / 'stills').mkdir(exist_ok=True); return list(ThreadPoolExecutor(2).map(lambda o: run('node', 'render.js', o, 'stills', a.stills, cwd=WORK, env=env), shapes))
    parts = {o: [WORK / f'{o}{i}.mp4' for i in range(a.workers)] for o in shapes}
    if not a.sound:
        for o in shapes:
            cut = [N * i // a.workers for i in range(a.workers + 1)]
            list(ThreadPoolExecutor(a.workers).map(lambda i: run('node', 'render.js', o, cut[i], cut[i + 1], parts[o][i], cwd=WORK, env=env), range(a.workers)))
    sound.make(PLAN, timing('flips'), WORK); (REPO / 'videos').mkdir(exist_ok=True)
    for o in shapes:
        (WORK / 'list.txt').write_text(''.join(f"file '{p}'\n" for p in parts[o])); out = REPO / 'videos' / f'logo-{NAME[o]}.mp4'
        run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', WORK / 'list.txt', '-i', WORK / 'sound.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', 21, '-maxrate', '7M', '-bufsize', '10M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-t', PLAN['length'], '-movflags', '+faststart', out)
        run('ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', 'scale=iw*2/3:ih*2/3:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', 25, '-maxrate', '2600k', '-bufsize', '5200k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out.with_name(f'logo-{NAME[o]}-web.mp4'))  # the portal's intro
        run('ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', out, '-frames:v', 1, '-q:v', 3, REPO / 'videos' / f'logo-{NAME[o]}-poster.jpg'); print(out, out.stat().st_size // 1024, 'KB')
if __name__ == '__main__': main()
