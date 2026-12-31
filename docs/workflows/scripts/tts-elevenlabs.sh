#!/usr/bin/env bash
set -euo pipefail

ENV_FILE="${ELEVENLABS_ENV:-$HOME/.config/elevenlabs/.env}"
MODEL_ID="${ELEVEN_MODEL_ID:-eleven_v4}"
OUT=""
TEXT=""
VOICE_ID=""

usage() {
  cat <<'EOF'
Usage: tts-elevenlabs.sh (--text FILE | --stdin) --out take.wav [--voice VOICE_ID]
API key: ELEVENLABS_API_KEY in ~/.config/elevenlabs/.env (never commit secrets).
Optional .env: ELEVENLABS_VOICE_ID, ELEVEN_STABILITY, ELEVEN_SIMILARITY, ELEVEN_STYLE.
EOF
  exit 2
}

TEXT_FILE=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --text) TEXT_FILE=$2; shift 2 ;;
    --stdin) TEXT=$(cat); shift ;;
    --out) OUT=$2; shift 2 ;;
    --voice) VOICE_ID=$2; shift 2 ;;
    --model) MODEL_ID=$2; shift 2 ;;
    -h|--help) usage ;;
    *) echo "unknown: $1" >&2; usage ;;
  esac
done

if [[ -n "${TEXT_FILE:-}" ]]; then
  TEXT=$(cat "$TEXT_FILE")
fi
[[ -n "$OUT" && -n "$TEXT" ]] || usage
[[ -f "$ENV_FILE" ]] || { echo "tts-elevenlabs: missing $ENV_FILE" >&2; exit 1; }
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

API_KEY="${ELEVENLABS_API_KEY:-}"
VOICE_ID="${VOICE_ID:-${ELEVENLABS_VOICE_ID:-}}"
STAB="${ELEVEN_STABILITY:-0.75}"
SIM="${ELEVEN_SIMILARITY:-0.85}"
STYLE="${ELEVEN_STYLE:-0.15}"

[[ -n "$API_KEY" ]] || { echo "tts-elevenlabs: ELEVENLABS_API_KEY not set in $ENV_FILE" >&2; exit 1; }
[[ -n "$VOICE_ID" ]] || { echo "tts-elevenlabs: set --voice or ELEVENLABS_VOICE_ID in .env" >&2; exit 1; }

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
printf '%s' "$TEXT" >"$WORK/text.txt"
BODY="$WORK/body.json"
python3 - "$WORK/text.txt" "$BODY" "$MODEL_ID" "$STAB" "$SIM" "$STYLE" <<'PY'
import json
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8")
Path(sys.argv[2]).write_text(
    json.dumps(
        {
            "text": text,
            "model_id": sys.argv[3],
            "voice_settings": {
                "stability": float(sys.argv[4]),
                "similarity_boost": float(sys.argv[5]),
                "style": float(sys.argv[6]),
                "use_speaker_boost": True,
            },
        },
        ensure_ascii=False,
    ),
    encoding="utf-8",
)
PY

mkdir -p "$(dirname "$OUT")"
curl -fsS -X POST "https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}?output_format=pcm_44100" \
  -H "xi-api-key: ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d @"$BODY" \
  -o "$WORK/pcm.raw"

FFMPEG=${FFMPEG:-ffmpeg}
$FFMPEG -nostdin -y -v error -f s16le -ar 44100 -ac 1 -i "$WORK/pcm.raw" -ar 48000 -ac 2 "$OUT"
echo "tts-elevenlabs: wrote $OUT"