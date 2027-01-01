#!/bin/bash
# Usage: ./build.sh source-clip.mp4
# Needs ffmpeg, Node with Playwright, pip: numpy scipy soundfile opencv-python-headless fonttools onnxruntime
# gd.json already holds the lettering and the Madhya Pradesh outline; gfxdata.py made it.
set -euo pipefail; SRC=$(realpath "$1"); cd "$(dirname "$0")"; mkdir -p output mk br; get(){ [ -s "$1" ] || curl -fsSL -A Mozilla/5.0 -o "$1" "$2"; }
get yunet.onnx https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx
get rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
get H.otf https://mirrors.ctan.org/fonts/tex-gyre/opentype/texgyreheros-bold.otf
get Ti.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/tirodevanagarihindi/TiroDevanagariHindi-Regular.ttf
for i in 41192 50109 21587 28902 28889; do get mk/$i.mp4 https://assets.mixkit.co/videos/$i/$i-1080.mp4; done   # Mixkit Stock Video Free License
cp "$SRC" in.mp4; ffmpeg -v error -y -i in.mp4 -vf fps=30 -c:v libx264 -crf 10 -preset veryfast -an cfr.mp4
python3 face.py >/dev/null; python3 matte.py 1.5-4.3 7.0-11.9 27.5-32.0 36.8-39.2 41.2-43.9 53.1-55.0
python3 sprites.py; node shot.cjs sp.html sp.png 1000 "$(python3 -c "import json;print(json.load(open('sp.json'))[1])")"
python3 - <<'P'
import subprocess,os; from plan import *
for k,(a,b,c,o,cx) in enumerate(BR):
    os.makedirs(f'br/{k}',exist_ok=True); v='' if c==28902 else f'crop=ih*9/16:ih:iw*{cx}-ih*9/32:0,'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(o),'-i',f'mk/{c}.mp4','-t',str(b-a+.1),'-vf',v+'scale=1080:1920:flags=bicubic,fps=30','-q:v','2',f'br/{k}/%03d.jpg'],check=True)
P
python3 jobs.py; for k in 0 1 2; do node gfx.cjs run $k 3 & done; wait
python3 audio.py; for k in 0 1 2 3; do python3 render.py $((k*482)) $(((k+1)*482)) p$k.mp4 & done; wait
printf 'file p%d.mp4\n' 0 1 2 3 > l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy vid.mp4
for m in music nomusic; do ffmpeg -v error -y -i vid.mp4 -i mix_$m.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -c:v libx264 -preset veryfast -crf 20 -maxrate 8M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart output/reel-$m.mp4; done
