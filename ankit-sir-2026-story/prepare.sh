#!/bin/bash
# Makes the files page.html needs that are not stored in git: fonts, paper grain, clip frames.
set -euo pipefail; cd "$(dirname "$0")"
F=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in khand/Khand-Bold khand/Khand-SemiBold tirodevanagarihindi/TiroDevanagariHindi-Regular; do
  n=$(basename $f).ttf; [ -s "$n" ] || curl -fsSL -m 60 -o "$n" "$F/$f.ttf"; done
python3 - <<'P'
import numpy as np,subprocess
g=np.clip(128+np.random.default_rng(3).normal(0,1,(960,540))*7,0,255).astype('uint8')
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','540x960','-i','-','-vf','scale=1080:1920:flags=bicubic','grain.png'],input=g.tobytes(),check=True)
P
for c in clips/*.mp4; do n=$(basename "$c" .mp4); mkdir -p fr/$n; ffmpeg -v error -y -i "$c" -q:v 2 fr/$n/%03d.jpg; done
