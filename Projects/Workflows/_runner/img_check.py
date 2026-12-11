"""Blank / flat render gate (shared by step runner flows).

usage: python -I img_check.py "<folder>" [--glob "*.png"] [--fg] [--max-age-min 30] [--min-std 6]

Every matching image modified in the last --max-age-min minutes is checked (older ones = not from this
run: listed as OLD, skipped; at least one fresh image required):
  - not flat: luminance std >= --min-std, and no single color covers > 97% of the image
  - --fg (transparent product layers, *_fg.png): product (alpha > 0) covers 1-97% of the frame
Prints IMG OK / IMG BLANK per file, then IMGCHECK PASS or IMGCHECK FAIL. Exit 1 on FAIL.
"""
import argparse, glob, os, sys, time
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("folder"); ap.add_argument("--glob", default="*.png"); ap.add_argument("--fg", action="store_true")
ap.add_argument("--max-age-min", type=float, default=30); ap.add_argument("--min-std", type=float, default=6)
a = ap.parse_args()
files = sorted(glob.glob(os.path.join(a.folder, a.glob)))
if not files: print(f"IMGCHECK FAIL: no {a.glob} in {a.folder}"); sys.exit(1)
bad = fresh = 0; cut = time.time() - a.max_age_min * 60
for f in files:
    n = os.path.basename(f)
    if os.path.getmtime(f) < cut: print(f"OLD {n} (older than {a.max_age_min:g} min: not from this run, skipped)"); continue
    fresh += 1
    try:
        im = Image.open(f); im.load()
    except Exception as e:
        print(f"IMG BLANK {n}: unreadable ({e})"); bad += 1; continue
    rgba = np.asarray(im.convert("RGBA"))
    small = np.asarray(im.convert("RGBA").resize((200, 200), Image.NEAREST))
    alpha = rgba[..., 3] > 0
    probs = []
    if a.fg:
        cov = 100 * alpha.mean()
        if not 1 <= cov <= 97: probs.append(f"product covers {cov:.1f}% of the frame (want 1-97%)")
        px = rgba[alpha][:, :3] if alpha.any() else rgba[..., :3].reshape(-1, 3)
    else:
        px = rgba[..., :3].reshape(-1, 3); cov = None
    std = px.astype(float).mean(-1).std() if len(px) else 0.0
    if std < a.min_std: probs.append(f"flat: luminance std {std:.1f} < {a.min_std:g}")
    q = (small[..., :3] // 8).reshape(-1, 3)
    if not a.fg:
        _, cnt = np.unique(q, axis=0, return_counts=True)
        top = 100 * cnt.max() / len(q)
        if top > 97: probs.append(f"one color covers {top:.0f}%")
    info = f"std {std:.1f}" + (f", product {cov:.1f}%" if cov is not None else "")
    if probs: print(f"IMG BLANK {n}: " + "; ".join(probs)); bad += 1
    else: print(f"IMG OK {n} ({info})")
if not fresh: print(f"IMGCHECK FAIL: no image in {a.folder} is newer than {a.max_age_min:g} min (render did not write?)"); sys.exit(1)
print(f"IMGCHECK {'FAIL' if bad else 'PASS'}: {fresh - bad}/{fresh} ok" + (" -> blank/flat renders: check the log, do NOT show them to the user" if bad else ""))
sys.exit(1 if bad else 0)
