#!/bin/bash
# Makes the film again in .work/child-apps.  films/child-apps/build.sh FOLDER_WITH_THE_APP_REPOS
# Needs node with playwright, ffmpeg, and python3 with kokoro-onnx soundfile numpy scipy (PYTHON=... to choose one).
set -e
here=$(cd "$(dirname "$0")" && pwd); repos=$(cd "$1" && pwd); py=${PYTHON:-python3}; w="$here/../../.work/child-apps"
mkdir -p "$w"/{apps,clips,icons,out}; cp "$here"/* "$w"; cd "$w"
hf=https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main; voice=$(python3 -c "import json;print(json.load(open('script.json'))['voice'])")
[ -f model.onnx ] || curl -fL -o model.onnx $hf/onnx/model.onnx
[ -f $voice.bin ] || curl -fL -o $voice.bin $hf/voices/$voice.bin
[ -f baloo2.woff2 ] || { npm pack -s @fontsource-variable/baloo-2 && tar xzf fontsource*.tgz && cp package/files/baloo-2-latin-wght-normal.woff2 baloo2.woff2; }
icons=https://raw.githubusercontent.com/net13200/SugiGames/main/icons
for i in sugipaint.png tune-town.png one.png katantanim.png einsof.png heshbon.png dragon-dungeon.png sugi-chess.png sugi-productions.svg; do [ -f icons/$i ] || curl -fsL -o icons/$i $icons/$i; done
# copies of the apps, in English; the real ones are never touched
rm -rf apps; mkdir apps
for r in one three-years-old math-kids math-kids2 spelling-bee sugipaint music-dashboard chess; do mkdir apps/$r; git -C "$repos/$r" archive HEAD | tar x -C apps/$r; done
mkdir apps/one-before; git -C "$repos/one" archive 35407ed | tar x -C apps/one-before   # while it still had the little numbers
python3 prep.py; node rec.cjs
$py voice.py; $py music.py; ffmpeg -v error -y -i mix0.wav -af loudnorm=I=-16:TP=-1.5:LRA=9 -ar 48000 mix.wav
n=$(python3 -c "import json;print(int(json.load(open('timeline.json'))['dur']*30))"); q=$((n/4+1)); rm -f out/part-*
for i in 0 1 2 3; do e=$(((i+1)*q)); node render.cjs $((i*q)) $((e>n?n:e)) & done; wait
printf "file '%s'\n" out/part-*.mp4 > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest "$here/../../videos/child-friendly-apps.mp4"
