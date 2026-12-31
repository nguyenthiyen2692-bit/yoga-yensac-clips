#!/usr/bin/env bash
# Vendored substitute for jang-skills es-product-film/scripts/av-gates.sh (ffmpeg/ffprobe).
set -euo pipefail

FILE=""
DURATION=""
FPS=""
LUFS=""
LUFS_TOL="0.5"
TP=""
SIZE=""
FAIL=0
PASS=0

usage() {
  cat <<'EOF'
Usage: av-gates.sh <clip.mp4> --duration SEC --fps N --lufs TARGET --lufs-tol TOL --tp MAX_TP --size WxH
EOF
  exit 2
}

[[ $# -ge 1 ]] || usage
FILE=$1
shift
while [[ $# -gt 0 ]]; do
  case "$1" in
    --duration) DURATION=$2; shift 2 ;;
    --fps) FPS=$2; shift 2 ;;
    --lufs) LUFS=$2; shift 2 ;;
    --lufs-tol) LUFS_TOL=$2; shift 2 ;;
    --tp) TP=$2; shift 2 ;;
    --size) SIZE=$2; shift 2 ;;
    *) echo "av-gates: unknown arg $1" >&2; usage ;;
  esac
done

FFMPEG=${FFMPEG:-ffmpeg}
FFPROBE=${FFPROBE:-ffprobe}

gate() {
  local name=$1 ok=$2 detail=$3
  if [[ "$ok" == "1" ]]; then
    PASS=$((PASS + 1))
    echo "PASS  $name — $detail"
  else
    FAIL=$((FAIL + 1))
    echo "FAIL  $name — $detail" >&2
  fi
}

[[ -f "$FILE" ]] || { echo "av-gates: missing file $FILE" >&2; exit 2; }

PROBE_JSON=$($FFPROBE -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_frames,pix_fmt,color_space,color_transfer,color_primaries:format=duration -of json "$FILE")
A_JSON=$($FFPROBE -v error -select_streams a:0 -show_entries stream=codec_name -of json "$FILE")
DUR=$(python3 -c "import json,sys; d=json.load(sys.stdin); print(d['format'].get('duration','0'))" <<<"$PROBE_JSON")
W=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; print(s.get('width',0))" <<<"$PROBE_JSON")
H=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; print(s.get('height',0))" <<<"$PROBE_JSON")
PFR=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; print(s.get('avg_frame_rate','0/1'))" <<<"$PROBE_JSON")
NB=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; print(s.get('nb_frames') or '')" <<<"$PROBE_JSON")
PF=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; print(s.get('pix_fmt',''))" <<<"$PROBE_JSON")
HAS_A=$(python3 -c "import json,sys; d=json.load(sys.stdin); print(1 if d.get('streams') else 0)" <<<"$A_JSON")

if [[ -n "$DURATION" ]]; then
  OK=$(python3 -c "print(1 if abs(float('$DUR')-float('$DURATION'))<=0.05 else 0)")
  gate "duration" "$OK" "got ${DUR}s want ${DURATION}s"
fi

if [[ -n "$FPS" ]]; then
  OK=$(python3 -c "a,b='$PFR'.split('/'); f=float(a)/float(b) if float(b) else 0; print(1 if abs(f-float('$FPS'))<0.02 else 0)")
  gate "fps" "$OK" "avg_frame_rate=$PFR want $FPS"
fi

if [[ -n "$FPS" && -n "$DURATION" ]]; then
  WANT=$(( $(python3 -c "print(int(round(float('$DURATION')*float('$FPS'))))") ))
  if [[ -n "$NB" && "$NB" != "0" ]]; then
    GOT=$NB
  else
    GOT=$(python3 -c "print(int(round(float('$DUR')*float('$FPS'))))")
  fi
  OK=$(python3 -c "print(1 if int('$GOT')==int('$WANT') else 0)")
  gate "frame_count" "$OK" "got $GOT want $WANT"
fi

if [[ -n "$SIZE" ]]; then
  SW=${SIZE%x*}
  SH=${SIZE#*x}
  OK=$(python3 -c "print(1 if int('$W')==int('$SW') and int('$H')==int('$SH') else 0)")
  gate "resolution" "$OK" "got ${W}x${H} want ${SIZE}"
fi

OK=$(python3 -c "print(1 if '$PF'=='yuv420p' else 0)")
gate "pix_fmt" "$OK" "got $PF want yuv420p"

OK=$(python3 -c "import json,sys; s=json.load(sys.stdin)['streams'][0]; cp=s.get('color_primaries',''); ct=s.get('color_transfer',''); ok=cp in ('bt709','') and ct in ('bt709',''); print(1 if ok else 0)" <<<"$PROBE_JSON")
gate "color_bt709" "$OK" "primaries/transfer from stream metadata"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
$FFMPEG -nostdin -v error -i "$FILE" -filter_complex "[0:a]ebur128=framelog=0:peak=true" -f null - 2>"$TMP/ebur.txt" || true
I=$(grep -Eo 'I:[[:space:]]*-?[0-9.]+' "$TMP/ebur.txt" | tail -1 | awk '{print $2}')
TPM=$(grep -Eo 'Peak:[[:space:]]*-?[0-9.]+' "$TMP/ebur.txt" | tail -1 | awk '{print $2}')
I=${I:--99}
TPM=${TPM:--99}

if [[ -n "$LUFS" ]]; then
  OK=$(python3 -c "print(1 if abs(float('$I')-float('$LUFS'))<=float('$LUFS_TOL') else 0)")
  gate "integrated_lufs" "$OK" "I=$I LUFS target $LUFS ± $LUFS_TOL"
fi
if [[ -n "$TP" ]]; then
  OK=$(python3 -c "print(1 if float('$TPM')<=float('$TP')+0.05 else 0)")
  gate "true_peak" "$OK" "Peak=$TPM dBTP max $TP"
fi

OK=$HAS_A
gate "audio_stream" "$OK" "muxed audio present"

F0="$TMP/f0.png"
F1="$TMP/fl.png"
$FFMPEG -nostdin -v error -i "$FILE" -vf "select=eq(n\,0)" -vframes 1 "$F0" 2>/dev/null || true
$FFMPEG -nostdin -v error -sseof -0.04 -i "$FILE" -vframes 1 "$F1" 2>/dev/null || true
if [[ -f "$F0" && -f "$F1" ]]; then
  Y0=$(python3 - "$F0" <<'PY'
from PIL import Image
import sys
im = Image.open(sys.argv[1]).convert("YCbCr")
y = list(im.getdata())
vals = [p[0] for p in y]
print(int(round(sum(vals)/len(vals))))
PY
)
  YL=$(python3 - "$F1" <<'PY'
from PIL import Image
import sys
im = Image.open(sys.argv[1]).convert("YCbCr")
y = list(im.getdata())
vals = [p[0] for p in y]
print(int(round(sum(vals)/len(vals))))
PY
)
  OK=$(python3 -c "print(1 if abs(int('$Y0')-230)<=25 else 0)")
  gate "frame0_luma" "$OK" "avg Y≈$Y0 (want ~230 flat open)"
  OK=$(python3 -c "print(1 if int('$YL')<=32 else 0)")
  gate "lastframe_black" "$OK" "avg Y≈$YL (want ≤32 TV black)"
else
  gate "frame_bookends" "0" "could not decode first/last frames"
fi

TOTAL=$((PASS + FAIL))
echo "av-gates: $PASS/$TOTAL checks passed"
if [[ "$FAIL" -gt 0 ]]; then
  echo "AV_GATES_FAIL"
  exit 1
fi
echo "AV_GATES_ALL_PASS"
exit 0