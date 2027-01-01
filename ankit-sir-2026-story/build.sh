#!/bin/bash
# ./build.sh                  speech and transitions only
# ./build.sh SONG [START]     also mixes your own song file, lowered under every speech line
set -euo pipefail; SONG=${1:+$(realpath "$1")}; START=${2:-0}; cd "$(dirname "$0")"
./prepare.sh; node render.mjs ev
for k in 0 1 2 3; do a=$((k*507)); b=$((a+507)); [ $b -le 2025 ] || b=2025; node render.mjs vid $a $b part$k.mp4 & done; wait
printf "file 'part%s.mp4'\n" 0 1 2 3 > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 video.mp4
mux(){ ffmpeg -v error -y -i video.mp4 -i "$1" -map 0:v -map 1:a -c:v copy -af "$2" -c:a aac -b:a 192k -ar 48000 -movflags +faststart "output/$3"; }
mkdir -p output; python3 music.py --no-music; mux nomusic.wav "volume=-1dB" ankit-sir-2026-story-no-music.mp4
if [ -n "$SONG" ]; then python3 music.py --song "$SONG" --song-start "$START"; mux song.wav "loudnorm=I=-14:TP=-1.5:LRA=14" ankit-sir-2026-story-song.mp4; fi
