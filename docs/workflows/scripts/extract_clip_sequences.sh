#!/usr/bin/env bash
# Extract 1080x1920 lanczos JPEG frame sequences from Veo source clips cleanly.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
EXAMPLE_DIR="$(cd "$SCRIPT_DIR/../examples/cvg-03" && pwd)"
CLIP_DIR="${1:-$EXAMPLE_DIR/media}"
SEQ_DIR="${2:-$EXAMPLE_DIR/stage/media/seq}"

mkdir -p "$SEQ_DIR/clip1" "$SEQ_DIR/clip2"

echo "Extracting Beat 1 sequence (0.25s .. 4.25s, 24fps -> 96 frames)..."
ffmpeg -y -v error \
  -ss 0.25 -t 4.00 -i "$CLIP_DIR/clip1-hook.mp4" \
  -vf "fps=24,scale=1080:1920:flags=lanczos" \
  -q:v 2 -start_number 0 "$SEQ_DIR/clip1/f%04d.jpg"

echo "Extracting Beat 3 sequence (0.00s .. 2.75s, 24fps -> 66 frames, stops cleanly before head-tilt)..."
ffmpeg -y -v error \
  -ss 0.00 -t 2.75 -i "$CLIP_DIR/clip2-fix.mp4" \
  -vf "fps=24,scale=1080:1920:flags=lanczos" \
  -q:v 2 -start_number 0 "$SEQ_DIR/clip2/f%04d.jpg"

echo "Done: clip1=$(ls -1 "$SEQ_DIR/clip1" | wc -l | tr -d ' ') frames, clip2=$(ls -1 "$SEQ_DIR/clip2" | wc -l | tr -d ' ') frames."
