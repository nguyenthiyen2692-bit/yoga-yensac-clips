#!/usr/bin/env python3
"""Measure actual rendered WCAG contrast behind visible KineticWord boxes."""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

def srgb_to_lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def rel_lum(rgb):
    lin = srgb_to_lin(rgb.astype(np.float64))
    return 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]

def wcag_cr(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: check_contrast.py <stills_dir> [bounds.json]")
    stills_dir = sys.argv[1]
    bounds_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(stills_dir, 'bounds.json')
    if not os.path.isfile(bounds_path):
        sys.exit(f"Missing bounds.json at {bounds_path}. Pass path explicitly or generate via window.__fits().")
    with open(bounds_path) as f:
        bounds = json.load(f)

    # Ink colors
    ink_white = rel_lum(np.array([251, 248, 242]))  # #fbf8f2
    ink_dark = rel_lum(np.array([28, 35, 43]))      # #1c232b

    worst_all = 999.0
    for fname, info in sorted(bounds.items()):
        t = info['t']
        fits = info['fits']
        if not fits:
            continue
        img = np.array(Image.open(os.path.join(stills_dir, fname)).convert('RGB'))
        H, W, _ = img.shape
        lum = rel_lum(img)
        is_beat2 = 3.93737 <= t < 7.87474

        for w in fits:
            l = max(0, w['l'] - 10)
            r = min(W, w['r'] + 10)
            top = max(0, w['t'] - 10)
            bot = min(H, w['b'] + 10)
            crop_lum = lum[top:bot, l:r]
            if is_beat2:
                # Beat 2 dark ink #1c232b on #fbf8f2 / mist paper: exclude dark glyph + halo (lum < 0.70)
                mask = crop_lum > 0.70
                if not mask.any():
                    continue
                bg_p05 = float(np.percentile(crop_lum[mask], 5))
                bg_med = float(np.median(crop_lum[mask]))
                cr_p05 = wcag_cr(ink_dark, bg_p05)
                cr_med = wcag_cr(ink_dark, bg_med)
                print(f"{fname} (t={t:.2f}s) | {w['text']!r} box=({w['l']},{w['t']},{w['r']},{w['b']}) | dark-ink minCR(p05)={cr_p05:.2f}:1 medCR={cr_med:.2f}:1")
                worst_all = min(worst_all, cr_p05)
            else:
                # Beat 1 / 3 white #fbf8f2 text over scrim: erode away glyph + 4px AA halo (lum > 0.35)
                glyph_mask = Image.fromarray(((crop_lum > 0.32) * 255).astype(np.uint8))
                dilated = np.array(glyph_mask.filter(ImageFilter.MaxFilter(9))) > 0
                bg_mask = ~dilated
                if not bg_mask.any():
                    continue
                bg_vals = crop_lum[bg_mask]
                bg_p95 = float(np.percentile(bg_vals, 95))
                bg_p99 = float(np.percentile(bg_vals, 99))
                bg_max = float(np.max(bg_vals))
                cr_p95 = wcag_cr(ink_white, bg_p95)
                cr_p99 = wcag_cr(ink_white, bg_p99)
                cr_max = wcag_cr(ink_white, bg_max)
                worst_all = min(worst_all, cr_p99)
                print(f"{fname} (t={t:.2f}s) | {w['text']!r} box=({w['l']},{w['t']},{w['r']},{w['b']}) | CR(p95)={cr_p95:.2f}:1 CR(p99)={cr_p99:.2f}:1 CR(max)={cr_max:.2f}:1 (bg_p99_lum={bg_p99:.3f})")

    print(f"\nWORST_CR_P99_OR_P05 = {worst_all:.2f}:1")
    sys.exit(0 if worst_all >= 4.5 else 1)

if __name__ == '__main__':
    main()
