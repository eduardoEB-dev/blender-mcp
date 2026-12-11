# Paint From Image workflow CLI (host Python, stdlib + numpy/PIL). See SPEC.md.
#   python -I paint_image.py prep  --blend <file.blend> --object "<name>" --work <dir> \
#                             [--cut auto|none|<y>] [--back-axis auto|+y|-y]
#   (labels / align / auto / region / preview / export: later phases)
import argparse, glob, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BL_PAINT = os.path.join(HERE, "bl_paint.py")


def blender_exe():
    env = os.environ.get("BLENDER_EXE")
    if env: return env
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not found: sys.exit("Blender not found; set BLENDER_EXE")
    return found[-1]


def prep(args):
    if not os.path.isfile(args.blend): sys.exit("No such blend: %s" % args.blend)
    st = os.stat(args.blend)
    if st.st_size > 1024 ** 3: sys.exit("Blend over 1 GB (%.1f GB); refusing" % (st.st_size / 1024 ** 3))
    os.makedirs(args.work, exist_ok=True)
    out = os.path.join(args.work, "mesh.npz")
    cmd = [blender_exe(), "-b", args.blend, "--disable-autoexec",
           "--python-exit-code", "1", "--python", BL_PAINT, "--",
           args.object, out, args.cut, args.back_axis]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for l in p.stdout.splitlines():
        if l.startswith(("INPUT", "BACK ", "FRONT", "CUT", "OUTPUT", "BED", "MESH", "ERROR")):
            print(l)
    if p.returncode:
        print(p.stdout[-3000:]); print(p.stderr[-3000:])
        sys.exit("bl_paint.py failed")


# ---------------- labels ----------------
PALETTE = {  # name: (index, hex)  index 0 = background
    "bg":    (0, "#FFFFFF"),
    "Gold":  (1, "#F8C204"),
    "Blue":  (2, "#011AA3"),
    "Red":   (3, "#F2041B"),
    "Black": (4, "#080605"),
    "White": (5, "#F8F7F7"),
    "Beige": (6, "#F7C99B"),
}
HUE_NAMES = [("Blue", 214), ("Gold", 45), ("Red", 357), ("Beige", 28)]


def _to_hsv(rgb):
    r = rgb[..., 0] / 255.0
    g = rgb[..., 1] / 255.0
    b = rgb[..., 2] / 255.0
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    d = mx - mn
    v = mx
    s = np.where(mx > 0, d / mx, 0.0)
    h = np.zeros_like(mx)
    nz = d > 1e-9
    nr = nz & (mx == r)
    ng = nz & (mx == g) & ~nr
    nb = nz & ~nr & ~ng
    h[nr] = (60.0 * ((g[nr] - b[nr]) / d[nr])) % 360.0
    h[ng] = 60.0 * ((b[ng] - r[ng]) / d[ng]) + 120.0
    h[nb] = 60.0 * ((r[nb] - g[nb]) / d[nb]) + 240.0
    return h, s, v


def _mode_filter5(lab):
    h, w = lab.shape
    pad = np.pad(lab, 2, mode="edge").astype(np.int32)
    counts = np.zeros((h, w, 7), dtype=np.int32)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            counts += (pad[2 + dy:2 + dy + h, 2 + dx:2 + dx + w, None] == np.arange(7)[None, None, :]).astype(np.int32)
    return np.argmax(counts, axis=-1).astype(np.uint8)


def _small_to_neighbor(lab, min_area=30, iters=60):
    """Merge components < min_area px into their largest neighbor.
    Returns (lab, merged_count) where merged_count is the number of
    small components (not pixels) merged away."""
    h, w = lab.shape
    merged = 0
    for _ in range(iters):
        cur = -1
        best = 0
        for v in range(1, 7):
            n = int(np.count_nonzero(lab == v))
            if 0 < n < min_area and n > best:
                best = n
                cur = v
        if cur < 0:
            break
        v = np.zeros((h + 2, w + 2), dtype=bool)
        v[1:-1, 1:-1] = (lab == cur)
        neigh = np.zeros_like(lab)
        anyn = np.zeros((h, w), dtype=bool)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sl = (slice(2 + dy, h + 2 + dy), slice(2 + dx, w + 2 + dx))
            an = v[sl] & (lab[sl] > 0) & (lab[sl] != cur)
            neigh = np.where(an, lab[sl], neigh)
            anyn |= an
        m = anyn & (lab == cur)
        if not m.any():
            lab = _mode_filter5(lab)
            merged += 1
            break
        lab[m] = neigh[m]
        merged += 1
    return lab, merged


def _corner_bg(rgb, thresh=200):
    """Fix 1: background = flood fill of near-white pixels connected to the 4 corners."""
    h, w = rgb.shape[:2]
    near_white = rgb.min(axis=2) > thresh
    bg = np.zeros((h, w), dtype=bool)
    seen = np.zeros((h, w), dtype=bool)
    stack = []
    for (y, x) in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        if near_white[y, x] and not seen[y, x]:
            stack.append((y, x))
            seen[y, x] = True
    while stack:
        y, x = stack.pop()
        if not (0 <= y < h and 0 <= x < w) or seen[y, x]:
            continue
        if not near_white[y, x]:
            continue
        seen[y, x] = True
        bg[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and near_white[ny, nx]:
                stack.append((ny, nx))
    return bg


def labels(args):
    from PIL import Image

    image_path = args.image
    work_dir = args.work
    os.makedirs(work_dir, exist_ok=True)

    img = Image.open(image_path).convert("RGB")
    rgb = np.asarray(img, dtype=np.uint8)

    h, s, v = _to_hsv(rgb)

    # Fix 1: background = corner-connected near-white only.
    bg_mask = _corner_bg(rgb, thresh=200)

    # Parse optional beige box: x0,y0,x1,y1 (inclusive)
    beige_box = None
    if getattr(args, "beige_box", None):
        parts = [int(t) for t in args.beige_box.split(",")]
        if len(parts) != 4:
            sys.exit("--beige-box must be x0,y0,x1,y1 (4 ints)")
        beige_box = parts

    # Initialize label map
    lab = np.zeros(rgb.shape[:2], dtype=np.uint8)

    # Fix 2: brightness < 25% -> Black before hue test
    black_mask = (v < 0.25) & ~bg_mask
    lab[black_mask] = 4  # Black

    # Low saturation (and not black, not bg) -> White if bright else Black
    low_sat = (s < 0.20) & ~bg_mask & ~black_mask
    lab[low_sat & (v > 0.55)] = 5  # White
    lab[low_sat & (v <= 0.55)] = 4  # Black

    # Fix 3: only pixels INSIDE the beige box may be classified as Beige.
    # High saturation -> nearest hue (vectorized circular distance)
    sat_mask = (s >= 0.20) & ~bg_mask & ~black_mask & (lab == 0)
    if sat_mask.any():
        hs = h[sat_mask]
        dists = np.stack(
            [np.minimum(np.abs(hs - ref), 360 - np.abs(hs - ref))
             for _name, ref in HUE_NAMES],
            axis=1,
        )
        names = [name for name, _ref in HUE_NAMES]
        idxs = np.array([PALETTE[name][0] for name in names])
        best_i = np.argmin(dists, axis=1)
        # Beige (index 3 in HUE_NAMES) is only allowed inside the box
        if beige_box is not None:
            x0, y0, x1, y1 = beige_box
            ys, xs = np.nonzero(sat_mask)
            in_box = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
            is_beige = (np.array(names)[best_i] == "Beige")
            # Force beige candidates outside the box to the nearest non-beige hue
            forced = is_beige & ~in_box
            if forced.any():
                non_beige = [i for i, n in enumerate(names) if n != "Beige"]
                db = dists[forced][:, non_beige]
                best_i[forced] = np.array(non_beige)[np.argmin(db, axis=1)]
        lab[sat_mask] = idxs[best_i]

    # Mode filter (5x5)
    lab = _mode_filter5(lab)

    # Fix 4: merge small components into largest neighbor
    lab, merged = _small_to_neighbor(lab, min_area=30)

    # Save label map as PNG (indices 0-6)
    labels_png = Image.fromarray(lab.astype(np.uint8), mode="L")
    labels_path = os.path.join(work_dir, "labels.png")
    labels_png.save(labels_path)

    # Build preview: map labels to palette RGB
    pal = np.zeros((7, 3), dtype=np.uint8)
    for name, (idx, hexstr) in PALETTE.items():
        r = int(hexstr[1:3], 16)
        g = int(hexstr[3:5], 16)
        b = int(hexstr[5:7], 16)
        pal[idx] = [r, g, b]
    preview_rgb = pal[lab]
    preview = Image.fromarray(preview_rgb, mode="RGB")
    preview_path = os.path.join(work_dir, "labels_preview.png")
    preview.save(preview_path)

    # Report percentages
    total = rgb.shape[0] * rgb.shape[1]
    print("Label percentages (total pixels: %d):" % total)
    for name, (idx, hexstr) in PALETTE.items():
        n = int(np.count_nonzero(lab == idx))
        pct = 100.0 * n / total
        print("  %6s: %6.2f%%  (%d px)" % (name, pct, n))

    if beige_box is not None:
        x0, y0, x1, y1 = beige_box
        print("beige box: x0=%d y0=%d x1=%d y1=%d (w=%d h=%d)" % (x0, y0, x1, y1, x1 - x0 + 1, y1 - y0 + 1))

    print("merged %d specks" % merged)

    print("LABELS OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prep", help="export the mesh from Blender")
    p.add_argument("--blend", required=True)
    p.add_argument("--object", required=True)
    p.add_argument("--work", required=True)
    p.add_argument("--cut", default="auto", help="auto | none | <y>")
    p.add_argument("--back-axis", default="auto", help="auto | +y | -y")
    p.set_defaults(fn=prep)

    p2 = sub.add_parser("labels", help="classify image into palette label map")
    p2.add_argument("--image", required=True)
    p2.add_argument("--work", required=True)
    p2.add_argument("--beige-box", dest="beige_box", default=None,
                    help="x0,y0,x1,y1 — only pixels inside may be Beige; outside forces nearest non-beige hue")
    p2.set_defaults(fn=labels)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
