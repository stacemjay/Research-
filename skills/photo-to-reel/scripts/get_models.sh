#!/usr/bin/env bash
# Downloads the monocular depth model used for 2.5D parallax (~99 MB, Apache-2.0).
# Depth Anything V2 Small, ONNX export by fabio-sim/Depth-Anything-ONNX.
set -euo pipefail
DIR="$(cd "$(dirname "$0")/.." && pwd)/models"
mkdir -p "$DIR"
F="$DIR/depth_anything_v2_vits.onnx"
URL="https://github.com/fabio-sim/Depth-Anything-ONNX/releases/download/v2.0.0/depth_anything_v2_vits.onnx"
if [ -s "$F" ]; then echo "already present: $F"; exit 0; fi
curl -fL --retry 3 -o "$F.part" "$URL" && mv "$F.part" "$F"
echo "saved $F"
