#!/usr/bin/env bash
set -euo pipefail

IN=""
OUT=""
THRESH="${VO_TRIM_THRESH:--45dB}"
PAD="${VO_TRIM_PAD_MS:-40}"

usage() {
  echo "Usage: vo-trim.sh --in take.wav --out take-trim.wav" >&2
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --in) IN=$2; shift 2 ;;
    --out) OUT=$2; shift 2 ;;
    -h|--help) usage ;;
    *) usage ;;
  esac
done

[[ -n "$IN" && -n "$OUT" ]] || usage
[[ -f "$IN" ]] || { echo "vo-trim: missing $IN" >&2; exit 1; }

FFMPEG=${FFMPEG:-ffmpeg}
mkdir -p "$(dirname "$OUT")"
$FFMPEG -nostdin -y -v error -i "$IN" \
  -af "silenceremove=start_periods=1:start_silence=0.1:start_threshold=${THRESH}:stop_periods=1:stop_silence=0.15:stop_threshold=${THRESH},apad=pad_dur=${PAD}ms" \
  -ar 48000 -ac 2 "$OUT"
echo "vo-trim: $OUT"