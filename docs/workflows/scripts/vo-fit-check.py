#!/usr/bin/env python3
"""Verify trimmed VO takes fit their timeline slots (stdlib + wave; ffprobe optional)."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

FFPROBE = __import__("os").environ.get("FFPROBE") or shutil.which("ffprobe") or "ffprobe"
MIN_GAP_MS = 100.0


def wav_duration(path: Path) -> float:
    if path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    p = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        sys.exit(f"vo-fit-check: cannot read duration for {path}")
    return float(p.stdout.strip())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check VO take end times vs bar cuts.")
    ap.add_argument("--timing", type=Path, required=True, help="vo-timing JSON with starts map")
    ap.add_argument("--takes", type=Path, required=True, help="Directory of trimmed WAV takes")
    ap.add_argument("--cuts", type=Path, help="cuts.json or grid with beat times")
    ap.add_argument("--beat-cut", type=float, default=11.81211, help="Beat-4 cut seconds")
    ap.add_argument("--words", action="store_true", help="Accepted for HUONG-DAN parity (no-op)")
    ap.add_argument("--min-gap-ms", type=float, default=MIN_GAP_MS)
    args = ap.parse_args(argv)

    timing = json.loads(args.timing.read_text(encoding="utf-8"))
    starts: dict[str, float] = timing.get("starts") or {}
    if not starts:
        sys.exit("vo-fit-check: timing JSON missing starts map")

    beat_cut = args.beat_cut
    if args.cuts and args.cuts.is_file():
        raw = json.loads(args.cuts.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            for row in raw:
                if row.get("name") == "end-card":
                    beat_cut = float(row["t"])
        elif isinstance(raw, dict) and "bar_start_s" in raw:
            bars = raw["bar_start_s"]
            if len(bars) >= 4:
                beat_cut = float(bars[3])

    fail = 0
    for key, start in sorted(starts.items()):
        take = args.takes / f"{key}-trim.wav"
        if not take.is_file():
            take = args.takes / f"{key}.wav"
        if not take.is_file():
            print(f"FAIL missing take for {key}")
            fail += 1
            continue
        dur = wav_duration(take)
        end = start + dur
        gap_ms = (beat_cut - end) * 1000.0 if key.startswith("s03") else None
        if gap_ms is not None and gap_ms < args.min_gap_ms:
            print(f"FAIL {key}: end {end:.3f}s is only {gap_ms:.0f}ms before beat cut {beat_cut:.3f}s (need >={args.min_gap_ms}ms)")
            fail += 1
        else:
            extra = f", gap_to_beat4={gap_ms:.0f}ms" if gap_ms is not None else ""
            print(f"OK   {key}: start={start:.3f}s dur={dur:.3f}s end={end:.3f}s{extra}")

    if fail:
        print(f"VO_FIT_FAIL checks={fail}")
        return 1
    print("VO_FIT_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())