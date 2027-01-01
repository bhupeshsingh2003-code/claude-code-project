#!/bin/bash
# Full build: two finished MP4s and the cover in output/. Takes about two minutes on 4 cores.
set -euo pipefail; cd "$(dirname "$0")"
./prepare.sh
node render.mjs ev
python3 music.py & python3 music.py --no-music & wait
N=1368; Q=$((N/4))   # 45.6 s at 30 fps, rendered in four parts
for k in 0 1 2 3; do node render.mjs vid $((k*Q)) $((k*Q+Q)) part$k.mp4 & done; wait
printf "file 'part%s.mp4'\n" 0 1 2 3 > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 video.mp4
mux(){ ffmpeg -v error -y -i video.mp4 -i "$1" -map 0:v -map 1:a -c:v copy -af "$2" -c:a aac -b:a 192k -ar 48000 -movflags +faststart "output/$3"; }
mkdir -p output
mux mix.wav "loudnorm=I=-14:TP=-1.5:LRA=11" ankit-sir-2026-review.mp4
mux nomusic.wav "volume=-1dB" ankit-sir-2026-review-no-music.mp4
ffmpeg -v error -y -ss 1.9 -i output/ankit-sir-2026-review.mp4 -frames:v 1 -q:v 2 output/ankit-sir-2026-cover.jpg
