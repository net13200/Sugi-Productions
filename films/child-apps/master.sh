#!/bin/bash
# mix0.wav -> mix.wav at -16 LUFS, one fixed gain so that the music keeps its rise and fall
i=$(ffmpeg -hide_banner -i mix0.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -i mix0.wav -af "volume=$(python3 -c "print(-16-($i))")dB,alimiter=limit=0.84:attack=4:release=80:level=0" -ar 48000 mix.wav
