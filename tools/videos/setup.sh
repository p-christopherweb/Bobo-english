#!/bin/bash
# Installe tout ce qu'il faut (voix, polices, sons) à côté de studio/. Usage : bash setup.sh
set -e
cd "$(dirname "$0")"
(apt-get update -q && apt-get install -y -q libegl1 libgl1 espeak-ng fluidsynth fluid-soundfont-gm) >/dev/null
[ -d venv ] || python3 -m venv venv
venv/bin/pip -q install skia-python numpy scipy soundfile fonttools brotli mido kokoro-onnx onnxruntime
mkdir -p assets voice
(cd assets; [ -f package.json ] || npm init -y >/dev/null; npm i --silent --ignore-scripts @iconify-json/noto @fontsource/lilita-one)
venv/bin/python - <<'P'
from fontTools.ttLib import TTFont
f = TTFont('assets/node_modules/@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2'); f.flavor = None; f.save('assets/lilita.ttf')
P
cd voice; [ -f package.json ] || npm init -y >/dev/null
npm i --silent --ignore-scripts kokoro-q8-shards@1.0.0
npm pack --silent kokoro-js@1.2.1 >/dev/null; mkdir -p kjs; tar xzf kokoro-js-1.2.1.tgz -C kjs
cat node_modules/kokoro-q8-shards/*.bin > kokoro.onnx
echo "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478  kokoro.onnx" | sha256sum -c -
../venv/bin/python - <<'P'
import numpy as np, glob, os
np.savez('voices.npz', **{os.path.basename(f)[:-4]: np.fromfile(f, np.float32).reshape(-1, 1, 256) for f in glob.glob('kjs/package/voices/[ab]*.bin')}); os.replace('voices.npz', 'voices.bin')
P
echo "Studio prêt."
