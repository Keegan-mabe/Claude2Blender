#!/bin/sh
# encode083.sh <frames_dir> <wav> <out.mp4> [scale e.g. 1080:1350]
set -e
F=$1; A=$2; O=$3; SC=${4:-}
VF="format=yuv420p"
[ -n "$SC" ] && VF="scale=$SC:flags=lanczos,format=yuv420p"
ffmpeg -y -loglevel error -framerate 30 -i "$F/%04d.png" -i "$A" -vf "$VF" -c:v libx264 -preset slow -crf 14 \
  -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \
  -c:a aac -b:a 256k -shortest "$O"
