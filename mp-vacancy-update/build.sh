#!/bin/bash
# Usage: ./build.sh source-clip.mp4   (needs ffmpeg, Node with Playwright, pip: numpy scipy soundfile fonttools opencv-python-headless)
set -euo pipefail; SRC=$(realpath "$1"); cd "$(dirname "$0")"; mkdir -p output
cp "$SRC" in.mp4; ffmpeg -v error -y -i in.mp4 -vf fps=30 -c:v libx264 -crf 10 -preset veryfast -an cfr.mp4
[ -s yunet.onnx ] || curl -fsSL -o yunet.onnx https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx
[ -s H.otf ] || curl -fsSL -o H.otf https://mirrors.ctan.org/fonts/tex-gyre/opentype/texgyreheros-bold.otf
python3 face.py >/dev/null; python3 sprites.py; node shot.cjs sp.html sp.png 1000 "$(python3 -c "import json;print(json.load(open('sp.json'))[1])")"
python3 audio.py; for k in 0 1 2 3; do python3 render.py $((k*482)) $(((k+1)*482)) p$k.mp4 & done; wait
printf 'file p%d.mp4\n' 0 1 2 3 > l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy vid.mp4
for m in music nomusic; do ffmpeg -v error -y -i vid.mp4 -i mix_$m.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -c:v libx264 -preset fast -crf 20 -maxrate 9M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart output/reel-$m.mp4; done
