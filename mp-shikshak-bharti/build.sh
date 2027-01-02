#!/bin/bash
# ./build.sh RAW_CLIP.mp4 [WORK_FOLDER]   ->   output/mp-shikshak-bharti-reel.mp4
set -euo pipefail; RAW=$(realpath "$1"); W=${2:-/tmp/mp-shikshak-work}; mkdir -p "$W/src"; W=$(realpath "$W"); cd "$(dirname "$0")"; mkdir -p output
get(){ [ -s "$1" ] || curl -fsSL -m 120 -o "$1" "$2"; }
get Pacifico.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/pacifico/Pacifico-Regular.ttf
get logo.png https://rojgarwithankit.com/wp-content/uploads/2023/09/cropped-RWA-Logo-512.png
get "$W/rvm.onnx" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
get "$W/yunet.onnx" https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
ffmpeg -v error -y -i "$RAW" -an -vf fps=30 -q:v 1 -qmin 1 "$W/src/%05d.jpg"; n=$(ls "$W/src" | wc -l); python3 face.py "$RAW" "$W"
for k in 0 1 2 3; do python3 matte.py "$W" $((k*n/4+1)) $(((k+1)*n/4)) & done; wait
python3 plate.py "$W"; python3 timeline.py "$W"; N=$(python3 -c "import json;print(json.load(open('data.json'))['n'])")
for k in 0 1 2 3; do python3 fg.py "$W" $((k*N/4)) $(((k+1)*N/4)) & done; wait
node render.mjs "$W/fg" ev; python3 sound.py "$RAW" "$W/mix.wav"
for k in 0 1 2 3; do node render.mjs "$W/fg" vid $((k*N/4)) $(((k+1)*N/4)) "$W/part$k.mp4" & done; wait
printf "file '$W/part%s.mp4'\n" 0 1 2 3 > "$W/parts.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/parts.txt" -i "$W/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest -movflags +faststart output/mp-shikshak-bharti-reel.mp4
