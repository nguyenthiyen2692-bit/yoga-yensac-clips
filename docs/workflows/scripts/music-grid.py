#!/usr/bin/env python3
"""Bar/beat grid from a music WAV (vendored substitute for jang-skills music-grid.py).

Uses ffmpeg/ffprobe only for decode; BPM from onset energy envelope (stdlib).
CLI matches HUONG-DAN: music-grid.py <wav> --out grid.json --fps 60 [--bpm BPM]
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from array import array
from pathlib import Path

FFMPEG = __import__("os").environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = __import__("os").environ.get("FFPROBE") or shutil.which("ffprobe") or "ffprobe"
BEATS_PER_BAR = 4


def run(cmd: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(cmd, capture_output=True, check=False)


def probe_duration(path: Path) -> tuple[float, int]:
    p = run(
        [
            FFPROBE,
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=sample_rate:format=duration",
            "-of",
            "json",
            str(path),
        ]
    )
    if p.returncode != 0:
        sys.exit(f"music-grid: ffprobe failed: {p.stderr.decode()[-400:]}")
    data = json.loads(p.stdout.decode())
    sr = int(data.get("streams", [{}])[0].get("sample_rate") or 48000)
    dur = float(data.get("format", {}).get("duration") or 0.0)
    if dur <= 0:
        sys.exit("music-grid: could not read audio duration")
    return dur, sr


def decode_mono_f32(path: Path, sr: int) -> array:
    p = run(
        [
            FFMPEG,
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ]
    )
    if p.returncode != 0:
        sys.exit(f"music-grid: ffmpeg decode failed: {p.stderr.decode()[-400:]}")
    samples = array("f")
    samples.frombytes(p.stdout)
    return samples


def smooth_envelope(samples: array, win: int) -> list[float]:
    n = len(samples)
    if n == 0:
        return []
    win = max(1, win)
    half = win // 2
    env: list[float] = []
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        s = 0.0
        for j in range(lo, hi):
            s += abs(samples[j])
        env.append(s / (hi - lo))
    return env


def estimate_bpm(env: list[float], sr: int, hop: int = 512) -> tuple[float, float]:
    if len(env) < hop * 4:
        return 120.0, 0.0
    frame_hz = sr / hop
    peaks: list[int] = []
    thresh = sum(env[::hop]) / max(1, len(env[::hop])) * 1.35
    last = -10_000
    min_gap = int(0.25 * frame_hz)
    for i in range(1, len(env) - 1):
        if i % hop != 0:
            continue
        if env[i] > thresh and env[i] >= env[i - 1] and env[i] >= env[i + 1] and i - last >= min_gap:
            peaks.append(i)
            last = i
    if len(peaks) < 3:
        return 120.0, 0.0
    intervals = [(peaks[i + 1] - peaks[i]) / frame_hz for i in range(len(peaks) - 1)]
    intervals = [x for x in intervals if 0.35 <= x <= 1.2]
    if not intervals:
        return 120.0, peaks[0] / sr
    iv = sorted(intervals)[len(intervals) // 2]
    bpm = 60.0 / iv
    while bpm < 60:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    bar0_s = peaks[0] / sr
    return bpm, bar0_s


def build_grid(
    source: str,
    duration_s: float,
    fps: float,
    bpm: float,
    bar0_s: float,
) -> dict:
    beat_s = 60.0 / bpm
    bar_s = beat_s * BEATS_PER_BAR
    n_bars = max(1, int(math.floor((duration_s - bar0_s) / bar_s)) + 1)
    bar_frames = bar_s * fps
    bar0_frame = bar0_s * fps
    bar_start_frames = [bar0_frame + i * bar_frames for i in range(n_bars)]
    film_frames = int(round(duration_s * fps))
    return {
        "source": source,
        "bpm": round(bpm, 4),
        "beat_s": beat_s,
        "bar_s": bar_s,
        "bar0_s": bar0_s,
        "n_bars": n_bars,
        "beats_per_bar": BEATS_PER_BAR,
        "duration_s": duration_s,
        "fps": float(fps),
        "bar_frames": bar_frames,
        "bar0_frame": bar0_frame,
        "film_frames": film_frames,
        "bar_start_frames": bar_start_frames,
        "bar_start_s": [round(f / fps, 6) for f in bar_start_frames],
        "substitute": "yoga-yensac-clips vendored music-grid.py (energy onset; verify BPM on full-length track)",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Measure BPM and bar grid for Yoga clip audio clock.")
    ap.add_argument("wav", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--fps", type=float, default=60.0)
    ap.add_argument("--bpm", type=float, default=0.0, help="Override detected BPM")
    ap.add_argument("--bar0", type=float, default=-1.0, help="Override bar0 offset seconds")
    args = ap.parse_args(argv)
    if not args.wav.is_file():
        sys.exit(f"music-grid: missing file {args.wav}")
    duration_s, sr = probe_duration(args.wav)
    samples = decode_mono_f32(args.wav, sr)
    env = smooth_envelope(samples, max(64, sr // 100))
    det_bpm, det_bar0 = estimate_bpm(env, sr)
    bpm = args.bpm if args.bpm > 0 else det_bpm
    bar0_s = args.bar0 if args.bar0 >= 0 else det_bar0
    grid = build_grid(args.wav.name, duration_s, args.fps, bpm, bar0_s)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(grid, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"music-grid: bpm={grid['bpm']} bar0={grid['bar0_s']:.3f}s bars={grid['n_bars']} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())