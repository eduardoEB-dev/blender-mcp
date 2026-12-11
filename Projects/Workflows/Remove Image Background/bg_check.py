"""Remove Image Background checks (run by step.py, never edit images).
python -I bg_check.py inspect <source>
python -I bg_check.py check <source> <cutout.png> <review dir>
Every run ends with one OK line (INSPECT OK / PNG OK) or a FAIL line."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def corners(a, k=8):
    h, w = a.shape[:2]
    return np.concatenate([a[:k, :k].reshape(-1, a.shape[2]), a[:k, -k:].reshape(-1, a.shape[2]),
                           a[-k:, :k].reshape(-1, a.shape[2]), a[-k:, -k:].reshape(-1, a.shape[2])])


def inspect(src):
    im = Image.open(src); a = np.asarray(im.convert("RGBA")).astype(int)
    print(f"SOURCE {os.path.basename(src)}: {im.width} x {im.height}, mode {im.mode}, format {im.format}")
    al = a[..., 3]
    if al.min() < 255: print(f"ALREADY HAS ALPHA: {100 * (al == 0).mean():.1f}% fully transparent")
    c = corners(a)[:, :3]; std = c.std(0).mean()
    print(f"CORNER COLOR mean {tuple(int(x) for x in c.mean(0))}, spread {std:.1f} -> background {'FLAT (contiguous select works)' if std < 12 else 'TEXTURED (needs traced mask)'}")
    print("INSPECT OK")


def check(src, png, rev):
    s = Image.open(src); o = Image.open(png); bad = []
    if o.format != "PNG": bad.append(f"not a PNG ({o.format})")
    if o.size != s.size: bad.append(f"size {o.size} != source {s.size}")
    a = np.asarray(o.convert("RGBA")).astype(int); al = a[..., 3]
    t, op = (al == 0).mean(), (al == 255).mean()
    print(f"ALPHA transparent {100 * t:.1f}%, opaque {100 * op:.1f}%, partial {100 * (1 - t - op):.1f}%")
    if not 0.05 <= t <= 0.95: bad.append(f"transparent {100 * t:.1f}% outside 5-95%")
    if (corners(a)[:, 3] > 0).any(): bad.append("a corner is not transparent")
    lab, n = nd.label(al > 128); sz = np.bincount(lab.ravel())[1:]
    big = int((sz > 0.005 * al.size).sum()); specks = int(((sz > 0) & (sz <= 0.005 * al.size)).sum())
    print(f"PIECES main {big}, stray specks {specks}")
    if specks > 20: bad.append(f"{specks} stray opaque specks (background left behind)")
    sa = np.asarray(s.convert("RGBA")).astype(int); bg = corners(sa)[:, :3].mean(0)
    edge = (al > 0) & (al < 255) | ((al == 255) & nd.binary_dilation(al == 0))
    halo = float((np.abs(a[edge][:, :3] - bg).sum(1) < 40).mean()) if edge.any() else 0.0
    print(f"HALO {100 * halo:.1f}% of edge pixels still background colour {tuple(int(x) for x in bg)}")
    if halo > 0.15: bad.append(f"halo {100 * halo:.1f}% > 15%")
    os.makedirs(rev, exist_ok=True)
    for name, col in (("light", (245, 245, 245)), ("dark", (25, 25, 25))):
        b = Image.new("RGBA", o.size, col + (255,)); b.alpha_composite(o.convert("RGBA"))
        p = os.path.join(rev, f"review_{name}.png"); b.convert("RGB").save(p); print(f"REVIEW {p}")
    for x in bad: print("FAIL " + x)
    if not bad: print(f"PNG OK {o.width} x {o.height}")
    return 1 if bad else 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "inspect": inspect(sys.argv[2])
    elif cmd == "check": sys.exit(check(*sys.argv[2:5]))
    else: sys.exit("usage: inspect <src> | check <src> <png> <review dir>")
