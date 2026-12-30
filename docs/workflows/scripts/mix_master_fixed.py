#!/usr/bin/env python3
"""Project-local fixed audio master for CVG-03: pads the VO bus to film duration before
asplit=2[vo][sc] so ffmpeg sidechaincompress never truncates music at last VO EOF (11.71s),
and applies a gentle yoga fade-out across 14.20s..14.98s on the End Card."""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
import numpy as np

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"


def sh(*a):
    r = subprocess.run(list(a), capture_output=True)
    if r.returncode != 0:
        sys.exit(f"mix_master_fixed: failed ({r.returncode}): {' '.join(map(str, a))[:200]}\n{r.stderr.decode()[-600:]}")
    return r


def decode(path, sr):
    raw = sh(FF, "-nostdin", "-v", "error", "-i", str(path), "-f", "f32le", "-ar", str(sr), "-ac", "2", "-").stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)


def jtail(txt):
    blocks = re.findall(r"\{[^{}]*\}", txt)
    if not blocks:
        sys.exit("mix_master_fixed: no loudnorm JSON in ffmpeg output")
    return json.loads(blocks[-1])


def ebur128(args_in, filt=None):
    cmd = [FF, "-hide_banner", "-nostats", "-nostdin"] + args_in
    cmd += (["-filter_complex", filt, "-map", "[o]"] if filt else ["-af", "ebur128=peak=true"]) + ["-f", "null", "-"]
    err = sh(*cmd).stderr.decode()
    i_vals = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    p_vals = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return (float(i_vals[-1]) if i_vals else None), (float(p_vals[-1]) if p_vals else None)


def limiter(ceil_db):
    return f",alimiter=limit={10 ** (ceil_db / 20):.6f}:attack=5:release=50:level=disabled:latency=1"


def take_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def windows(starts, takes_dir, total):
    vo = sorted((float(s), float(s) + take_len(os.path.join(takes_dir, k + "-trim.wav"))) for k, s in starts.items())
    merged = []
    for s, e in vo:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    mus, cur = [], 0.0
    for s, e in merged:
        a, b = cur + (0.5 if cur > 0 else 0.0), s - 0.1
        if b - a >= 0.5:
            mus.append((a, b))
        cur = e
    if total - cur - 0.5 >= 0.5:
        mus.append((cur + 0.5, total))
    return [tuple(w) for w in merged], mus


def loudness_of_windows(wav, wins):
    if not wins:
        return None
    parts = "".join(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS[w{i}];" for i, (s, e) in enumerate(wins))
    filt = parts + "".join(f"[w{i}]" for i in range(len(wins))) + f"concat=n={len(wins)}:v=0:a=1,ebur128=peak=true[o]"
    return ebur128(["-i", str(wav)], filt)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--music", required=True)
    ap.add_argument("--timing", required=True)
    ap.add_argument("--takes", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float, default=15.0)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.8)
    ap.add_argument("--lra", type=float, default=11.0)
    ap.add_argument("--music-gain", type=float, default=0.48)
    ap.add_argument("--vo-gain-db", type=float, default=3.5)
    ap.add_argument("--vo-ceil-db", type=float, default=-4.0)
    ap.add_argument("--fade-start", type=float, default=14.2)
    ap.add_argument("--fade-dur", type=float, default=0.78)
    ap.add_argument("--sr", type=int, default=48000)
    a = ap.parse_args()

    SR = a.sr
    starts = json.load(open(a.timing))["starts"]
    keys = list(starts)
    N = int(round(a.duration * SR))
    D = N / SR

    with tempfile.TemporaryDirectory() as SCR:
        rep, end_prev, clip = [], 0.0, False
        for k in keys:
            p = os.path.join(a.takes, k + "-trim.wav")
            dur = take_len(p)
            x = decode(p, SR)
            pk = float(np.abs(x).max())
            s = float(starts[k])
            e = s + dur
            pkg = pk * 10 ** (a.vo_gain_db / 20)
            tclip = pk >= 0.999
            clip |= tclip
            rep.append(f"VO {k}: start {s:.2f} s, {dur:.2f} s, end {e:.2f} s, peak {20*math.log10(max(pk,1e-9)):+.2f} dBFS")
            end_prev = max(end_prev, e)

        ins, fl = [], ""
        for i, k in enumerate(keys, start=1):
            ms = int(round(float(starts[k]) * 1000))
            ins += ["-i", os.path.join(a.takes, k + "-trim.wav")]
            fl += f"[{i}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[v{i}];"
        n = len(keys)
        vog = (f",volume={a.vo_gain_db}dB" if a.vo_gain_db else "") + (limiter(a.vo_ceil_db) if a.vo_ceil_db is not None else "")

        # Pad VO bus to full D BEFORE asplit so sidechaincompress keeps music running to D!
        fl += "".join(f"[v{j}]" for j in range(1, n + 1))
        fl += (
            f"amix=inputs={n}:normalize=0{vog},apad=whole_dur={D:.6f},atrim=end_sample={N},asplit=2[vo][sc];"
            f"[0:a]volume={a.music_gain},afade=t=out:st={a.fade_start:.3f}:d={a.fade_dur:.3f},atrim=end_sample={N}[m];"
            f"[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=40:release=400[md];"
            f"[md][vo]amix=inputs=2:normalize=0,atrim=end_sample={N}[out]"
        )

        mix = os.path.join(SCR, "mix-unity.wav")
        sh(FF, "-nostdin", "-y", "-v", "error", "-i", a.music, *ins, "-filter_complex", fl, "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_f32le", mix)

        TARGET = f"I={a.lufs:g}:TP={a.tp:g}:LRA={a.lra:g}"
        p1 = jtail(sh(FF, "-nostdin", "-nostats", "-hide_banner", "-i", mix, "-af", f"loudnorm={TARGET}:print_format=json", "-f", "null", "-").stderr.decode())
        af2 = (
            f"loudnorm={TARGET}:measured_I={p1['input_i']}:measured_LRA={p1['input_lra']}:measured_TP={p1['input_tp']}"
            f":measured_thresh={p1['input_thresh']}:offset={p1['target_offset']}:linear=true:print_format=json,aresample={SR},apad=whole_dur={D:.6f},atrim=end_sample={N}"
        )
        r2 = sh(FF, "-nostdin", "-nostats", "-hide_banner", "-y", "-i", mix, "-af", af2, "-ar", str(SR), "-c:a", "pcm_s24le", a.out)
        p2 = jtail(r2.stderr.decode())
        ntype = p2.get("normalization_type", "?")
        I, TP = ebur128(["-i", a.out])
        y = decode(a.out, SR)
        sp = 20 * math.log10(max(float(np.abs(y).max()), 1e-9))

        vo_w, mus_w = windows(starts, a.takes, N / SR)
        iv = loudness_of_windows(a.out, vo_w)
        im = loudness_of_windows(a.out, mus_w)

        rep += [
            f"settings: music-gain {a.music_gain}, vo-gain-db {a.vo_gain_db:+g}, vo-ceil-db {a.vo_ceil_db}, fade {a.fade_start:.2f}s+{a.fade_dur:.2f}s",
            f"pass 1: I {p1['input_i']} LUFS, TP {p1['input_tp']} dBTP",
            f"pass 2: output I {p2['output_i']}, TP {p2['output_tp']}; normalization_type: {ntype}",
            f"master: {len(y)} samples = {len(y)/SR:.6f} s (want {N}); ebur128: I {I:.2f} LUFS, TP {TP:+.2f} dBTP, sample peak {sp:+.2f} dBFS",
            f"balance: VO windows {sum(e-s for s,e in vo_w):.1f}s I {iv:.2f} LUFS | music-only windows {sum(e-s for s,e in mus_w):.1f}s I {im:.2f} LUFS | gap {iv-im:+.2f} LU",
            f"master sha256 {hashlib.sha256(open(a.out, 'rb').read()).hexdigest()}",
            f"any VO take clipped: {clip}",
        ]
        ok = (ntype == "linear" and len(y) == N and abs(I - a.lufs) <= 0.5 and TP <= a.tp + 0.3 and not clip)
        rep.append("RESULT: PASS (linear loudnorm)" if ok else "RESULT: FAIL")
        open(os.path.splitext(a.out)[0] + ".txt", "w").write("\n".join(rep) + "\n")
        print("\n".join(rep))
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
