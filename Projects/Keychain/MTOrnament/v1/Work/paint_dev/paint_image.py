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


def _mode_filter3(lab):
    """3x3 majority filter over the 7 classes (0-6)."""
    h, w = lab.shape
    pad = np.pad(lab, 1, mode="edge").astype(np.int32)
    counts = np.zeros((h, w, 7), dtype=np.int32)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            counts += (pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w, None] == np.arange(7)[None, None, :]).astype(np.int32)
    return np.argmax(counts, axis=-1).astype(np.uint8)


def _open1(mask):
    """1px morphological opening (erode then dilate) with a 4-connected cross struct element.
    Removes thin (<3px) features like shading rims; keeps thicker dark regions."""
    h, w = mask.shape
    m = mask.astype(np.uint8)
    # erode: min over 4 cross neighbours (pad with 0)
    mp = np.pad(m, 1, mode="constant")
    e = (mp[1:-1, 1:-1] & mp[1:-1, 2:] & mp[1:-1, :-2] & mp[:-2, 1:-1] & mp[2:, 1:-1]).astype(np.uint8)
    # dilate: max over 4 cross neighbours (pad with 0)
    ep = np.pad(e, 1, mode="constant")
    d = (ep[1:-1, 1:-1] | ep[1:-1, 2:] | ep[1:-1, :-2] | ep[:-2, 1:-1] | ep[2:, 1:-1]).astype(np.uint8)
    return d.astype(bool)


def _small_to_neighbor(lab, min_area=30):
    """Merge every connected component (4-connected, per label value) whose
    area < min_area px into its largest neighbour component.
    Returns (lab, small_count, merged_px)."""
    from scipy.ndimage import label as _lab_fn, sum as _nsum

    lab = lab.copy()
    h, w = lab.shape
    small_count = 0
    merged_px = 0

    # Gather all small components first (before any merges change adjacency)
    smalls = []
    for v in np.unique(lab):
        if v == 0:
            continue
        sub, n = _lab_fn(lab == v)
        if n <= 1:
            continue
        sizes = _nsum(lab == v, sub, range(1, n + 1))
        for ci in range(1, n + 1):
            if sizes[ci - 1] < min_area:
                smalls.append((v, ci, sub, sizes[ci - 1]))

    small_count = len(smalls)
    if not smalls:
        return lab, 0, 0

    # For each small component, find its largest 4-connected neighbour
    # that is not small and not bg.
    small_mask = np.zeros((h, w), dtype=bool)
    for v, ci, sub, sz in smalls:
        small_mask |= (sub == ci)

    # Pre-compute per-class total area (for weighting)
    vals = np.unique(lab)
    vals = vals[vals != 0]
    class_area = {int(v): int(np.count_nonzero(lab == v)) for v in vals}

    for v, ci, sub, sz in smalls:
        comp = (sub == ci) & small_mask
        if not comp.any():
            continue
        ny, nx = np.where(comp)
        # Collect 4-connected neighbours that are not small and not bg
        neigh_labels = {}
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ay = ny + dy
            ax = nx + dx
            valid = (ay >= 0) & (ay < h) & (ax >= 0) & (ax < w)
            ay_v = ay[valid]
            ax_v = ax[valid]
            nl = lab[ay_v, ax_v]
            ok = (nl > 0) & ~small_mask[ay_v, ax_v]
            if ok.any():
                for i in np.where(ok)[0]:
                    nv = int(nl[i])
                    neigh_labels[nv] = neigh_labels.get(nv, 0) + 1

        if not neigh_labels:
            # isolated speck: merge into bg
            lab[comp] = 0
            merged_px += int(comp.sum())
            continue

        # Pick neighbour with largest class area (tie: most frequent pixel)
        target = max(neigh_labels.items(),
                     key=lambda kv: (class_area.get(kv[0], 0), kv[1]))[0]
        lab[comp] = target
        merged_px += int(comp.sum())

    return lab, small_count, merged_px


def _corner_bg(rgb, thresh=200):
    """Fix 1: background = flood fill of near-white pixels connected to the 4 corners."""
    h, w = rgb.shape[:2]
    near_white = rgb.min(axis=2) > thresh
    bg = np.zeros((h, w), dtype=bool)
    seen = np.zeros((h, w), dtype=bool)
    stack = []
    for (y, x) in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        if near_white[y, x]:
            stack.append((y, x))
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

    # Parse REQUIRED beige box: x0,y0,x1,y1 (inclusive)
    if not getattr(args, "beige_box", None):
        print("ERROR --beige-box required, format: x0,y0,x1,y1")
        return 1
    parts = [int(t) for t in args.beige_box.split(",")]
    if len(parts) != 4:
        print("ERROR --beige-box must be x0,y0,x1,y1 (4 ints)")
        return 1
    beige_box = parts

    # Initialize label map
    lab = np.zeros(rgb.shape[:2], dtype=np.uint8)

    # Fix 2: brightness < 25% -> Black before hue test
    # Black only for dark regions >= ~3px thick (1px opening removes thin shading rims)
    black_mask = _open1((v < 0.25) & ~bg_mask)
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

    # Pin bg pixels to index 0 (flood-fill bg must not get hue-classified)
    lab[bg_mask] = 0

    # Mode filter (3x3)
    lab = _mode_filter3(lab)

    # Fix 4: merge small components into largest neighbor
    lab, small_count, merged_px = _small_to_neighbor(lab, min_area=30)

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

    print("small components < 30 px: %d" % small_count)
    print("merged %d specks (%d px)" % (small_count, merged_px))

    # Write labels.json for downstream auto/export
    import json as _json
    fg_px = int(np.count_nonzero(lab != 0))
    beige_px = int(np.count_nonzero(lab == 6))
    beige_pct = beige_px / fg_px if fg_px else 0.0
    counts = {name: int(np.count_nonzero(lab == idx)) for name, (idx, _hx) in PALETTE.items()}
    labels_json = {
        "image": image_path,
        "beige_box": beige_box,
        "min_area": 30,
        "mode": "3x3",
        "counts": counts,
        "fg_px": fg_px,
        "beige_pct": beige_pct,
    }
    with open(os.path.join(work_dir, "labels.json"), "w") as f:
        _json.dump(labels_json, f, indent=2)

    print("fg_px=%d beige_px=%d beige_pct=%.4f" % (fg_px, beige_px, beige_pct))
    print("LABELS OK")
    return 0


def _beige_gate(work_dir):
    import json as _json
    p = os.path.join(work_dir, "labels.json")
    if not os.path.isfile(p):
        print("ERROR labels.json missing (run labels first)")
        return 1
    with open(p) as f:
        d = _json.load(f)
    if d.get("beige_pct", 1.0) > 0.02:
        print("ERROR beige > 2%% (beige_pct=%.4f)" % d["beige_pct"])
        return 1
    return 0


PALETTE_NAMES = {1: "Gold", 2: "Blue", 3: "Red", 4: "Black", 5: "White", 6: "Beige"}


def _tri_adjacency(F):
    """Edge-sharing neighbour pairs (a, b) of triangles."""
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    e.sort(axis=1)
    t = np.tile(np.arange(len(F)), 3)
    key = e[:, 0].astype(np.int64) * (int(F.max()) + 1) + e[:, 1]
    o = np.argsort(key, kind="stable")
    k, t = key[o], t[o]
    same = k[1:] == k[:-1]
    return t[:-1][same], t[1:][same]


def _fix_walls_speckles(V, F, N, code, gold, up_nz=0.5, speck_mm2=1.5):
    """Steep tris (walls) take colour of highest adjacent up-facing region;
    then same-colour islands < speck_mm2 merge into dominant neighbour colour."""
    n = len(F)
    a, b = _tri_adjacency(F)
    cz = V[F][:, :, 2].mean(axis=1)
    area = 0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    fixed = gold | (N[:, 2] >= up_nz)          # trusted: back/bed + up-facing (image-sampled)
    lab = code.copy()
    lab[~fixed] = 0
    best_z = np.where(fixed, cz, -np.inf)
    # propagate: each unknown tri takes label of known neighbour with highest source z
    for _ in range(200):
        unk = lab == 0
        if not unk.any():
            break
        cand_z = np.full(n, -np.inf); cand_l = np.zeros(n, np.uint8)
        for x, y in ((a, b), (b, a)):
            m = unk[x] & ~unk[y] & ~gold[y]    # don't spread back-gold up walls
            order = np.argsort(best_z[y[m]])   # later write wins = highest z
            xs, ys = x[m][order], y[m][order]
            better = best_z[ys] > cand_z[xs]
            cand_z[xs[better]] = best_z[ys[better]]; cand_l[xs[better]] = lab[ys[better]]
        got = unk & (cand_l > 0)
        if not got.any():
            break
        lab[got] = cand_l[got]; best_z[got] = cand_z[got]
    lab[lab == 0] = 1
    # speckle cleanup on same-colour connected components
    for _ in range(4):
        same = lab[a] == lab[b]
        parent = np.arange(n)
        def find(x):
            while parent[x] != parent[parent[x]]:
                parent[x] = parent[parent[x]]
            return parent[x]
        # vectorised union by label propagation of min index
        comp = np.arange(n)
        sa, sb = a[same], b[same]
        while True:
            m = np.minimum(comp[sa], comp[sb])
            new = comp.copy()
            np.minimum.at(new, sa, m); np.minimum.at(new, sb, m)
            new = new[new]
            if np.array_equal(new, comp):
                break
            comp = new
        carea = np.bincount(comp, weights=area, minlength=n)
        small = (carea[comp] < speck_mm2) & ~gold
        if not small.any():
            break
        # vote: border-edge counts per (component, neighbour colour)
        diff = ~same
        x = np.concatenate([a[diff], b[diff]]); y = np.concatenate([b[diff], a[diff]])
        mk = small[x]
        votes = np.zeros((n, 7))
        np.add.at(votes, (comp[x[mk]], lab[y[mk]]), area[y[mk]])
        win = votes.argmax(axis=1)
        ch = small & (votes[comp].max(axis=1) > 0)
        if not ch.any():
            break
        lab[ch] = win[comp[ch]]
    print("walls fixed: %d tris; up-facing kept: %d" % (int((~fixed).sum()), int((fixed & ~gold).sum())))
    return lab


def auto(a):
    import json
    from PIL import Image

    work_dir = a.work
    if _beige_gate(work_dir):
        return 1

    npz = np.load(os.path.join(work_dir, "mesh.npz"))
    V = npz["V"]; F = npz["F"]; N = npz["N"]
    n_tri = len(F)

    lab = np.asarray(Image.open(os.path.join(work_dir, "labels.png")).convert("L"))
    h, w = lab.shape

    with open(os.path.join(work_dir, "align.json")) as fh:
        al = json.load(fh)
    sx, sy = al["scale_mm_per_px"]
    ox, oy = al["offset_mm"]
    minx, maxx, miny, maxy = al["mesh_bbox_mm"]
    img_x0, img_x1, img_y0, img_y1 = al["image_bbox_px"]
    img_w = img_x1 - img_x0 + 1
    img_h = img_y1 - img_y0 + 1

    eps = 0.05
    minz = float(V[:, 2].min())

    c = V[F].mean(axis=1)                       # triangle centroids
    cx, cy, cz = c[:, 0], c[:, 1], c[:, 2]

    bed = cz <= minz + eps
    back = N[:, 2] < -0.5
    gold = bed | back

    # map centroid (mm) -> image px
    u = (cx - minx) / (maxx - minx) * (img_w - 1)
    v = (1.0 - (cy - miny) / (maxy - miny)) * (img_h - 1)
    px = np.round(img_x0 + u).astype(int)
    py = np.round(img_y0 + v).astype(int)

    code = np.full(n_tri, 1, dtype=np.uint8)
    mfg = ~gold & (py >= 0) & (py < h) & (px >= 0) & (px < w)
    code[mfg] = np.asarray(lab[py[mfg], px[mfg]]).astype(np.uint8)
    code[code == 0] = 1                          # out-of-palette / bg -> Gold

    code = _fix_walls_speckles(V, F, N, code, gold)

    counts = np.bincount(code, minlength=7)
    print("auto depth-0 counts (tris):")
    for i in range(1, 7):
        print("  %s: %d" % (PALETTE_NAMES[i], counts[i]))
    np.savez(os.path.join(work_dir, "paint.npz"), code=code, label=code)
    print("AUTO OK")
    return 0


def export(a):
    import json, shutil, zipfile

    work_dir = a.work
    if _beige_gate(work_dir):
        return 1

    npz = np.load(os.path.join(work_dir, "mesh.npz"))
    V = npz["V"]; F = npz["F"]
    n_tri = len(F)
    pnt = os.path.join(work_dir, "paint.npz")
    if not os.path.exists(pnt):
        print("ERROR paint.npz missing (run auto first)")
        return 1
    pdata = np.load(pnt)
    code = pdata["code"]
    if len(code) != n_tri:
        print("ERROR paint.npz code length %d != triangle count %d" % (len(code), n_tri))
        return 1
    code_arr = code

    names = ["", "Gold", "RoyalBlue", "Red", "Black", "White", "Beige"]
    hexes = ["", "F8C204", "011AA3", "F2041B", "080605", "F8F7F7", "F7C99B"]
    used = sorted(set(code.tolist()) - {0})
    if not used:
        print("ERROR no colours in paint.npz")
        return 1

    # ---- build seed 3MF: 1 object, 1 part, extruder 1, per-tri paint_color ----
    tri_xml = []
    def paint_code(idx):
        """Encode filament index (0-6) as Bambu hex nibble string (read backwards)."""
        if idx <= 2: return format(idx << 2, "x")   # 0,4,8
        return "%xc" % (idx - 3)                     # 3->0c,4->1c,5->2c,6->3c
    for i in range(n_tri):
        v0, v1, v2 = F[i]
        tri_xml.append('<triangle v1="%d" v2="%d" v3="%d" paint_color="%s" extruder="1"/>' % (v0, v1, v2, paint_code(code[i])))
    vert_xml = []
    for i in range(len(V)):
        vert_xml.append('<vertex x="%.6f" y="%.6f" z="%.6f"/>' % (V[i, 0], V[i, 1], V[i, 2]))
    mats_xml = []
    for i in used:
        mats_xml.append('<filament_colour id="%d" name="%s" colour="#%s" />' % (i, names[i], hexes[i]))
    # Mesh is already final mm, back-downed to z=0, centred at origin ->
    # identity rotation/scale, pure translation to plate centre (128,128).
    T = '1 0 0 0 1 0 0 0 1 128 128 0'
    obj_xml = ('<object id="1" name="MTOrnament" type="model">'
               '<mesh><vertices>%s</vertices><triangles>%s</triangles></mesh>'
               '</object>') % ("\n".join(vert_xml), "\n".join(tri_xml))
    resources_inner = "".join(mats_xml) + obj_xml
    content = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<model unit="mm" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/1.0" '
               'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/physicalproperties/1.0" '
               'xmlns:c="http://schemas.microsoft.com/3dmanufacturing/custom/1.0">'
               '<metadata name="Application">paint_image</metadata>'
               '<resources>%s</resources>'
               '<build><item objectid="1" transform="%s"/></build>'
               '</model>') % (resources_inner, T)

    seed = os.path.join(work_dir, "MTOrnament_paint_seed.3mf")

    # ---- Metadata/project_settings.config (JSON) ----
    import json as _json
    palette_hex = ["#F8C204", "#011AA3", "#F2041B", "#080605", "#F8F7F7", "#F7C99B"]
    nf = len(palette_hex)
    variants = ["Direct Drive Standard", "Direct Drive High Flow", "Direct Drive E3D High Flow",
                "Bowden Standard", "Bowden High Flow", "Bowden E3D High Flow"]
    fvm = []
    for i in range(nf):
        for j in range(nf):
            fvm.append(str(0 if i == j else 280))
    project_cfg = {
        "nozzle_diameter": ["0.4"] * nf,
        "filament_colour": palette_hex,
        "filament_colour_type": ["1"] * nf,
        "filament_multi_colour": list(palette_hex),
        "filament_settings_id": ["Bambu PLA Basic @BBL X2D 0.4 nozzle"] * nf,
        "filament_type": ["PLA"] * nf,
        "filament_extruder_variant": variants * 2,
        "printable_area": ["0x0", "256x0", "256x256", "0x256"],
        "different_settings_to_system": [""] * nf,
        "flush_volumes_matrix": fvm
    }
    project_cfg_str = _json.dumps(project_cfg)

    # ---- Metadata/model_settings.config (XML) ----
    model_cfg = ('<?xml version="1.0" encoding="UTF-8"?>'
                  '<model_settings>'
                  '<plate>'
                   '<metadata key="plater_id" value="1"/>'
                   '<metadata key="plater_name" value="Plate 1"/>'
                  '<model_instance object_id="1" transform="1 0 0 0 1 0 0 0 1 128 128 0"/>'
                  '<metadata key="object_id" value="1"/>'
                  '</plate>'
                  '<object id="1">'
                  '<part id="1" subtype="normal_part" name="MTOrnament">'
                  '<metadata key="instance_id" value="0"/>'
                  '<metadata key="identify_id" value="1"/>'
                  '<metadata key="extruder" value="1"/>'
                  '</part>'
                  '</object>'
                  '</model_settings>')

    with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml",
                    '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                    '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                    '<Default Extension="config" ContentType="application/xml"/>'
                    '</Types>')
        zf.writestr("_rels/.rels",
                    '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                    '</Relationships>')
        zf.writestr("3D/3dmodel.model", content)
        zf.writestr("Metadata/project_settings.config", project_cfg_str)
        zf.writestr("Metadata/model_settings.config", model_cfg)

    # ---- numeric gates (Bambu Studio hang fix) ----
    gates = os.path.join(HERE, "gates_3mf.py")
    if os.path.isfile(gates):
        r3 = subprocess.run([sys.executable, gates, os.path.abspath(seed)],
                            capture_output=True, text=True, timeout=300)
        if r3.stdout:
            print(r3.stdout.rstrip())
        if r3.returncode != 0:
            if r3.stderr:
                print(r3.stderr.rstrip())
            print("ERROR gates_3mf.py exit %d — NOT copying" % r3.returncode)
            return 1

    produced = os.path.abspath(seed)

    # ---- read back: parse <mesh> directly from 3D/3dmodel.model ----
    import re as _re
    import zipfile as _zip
    try:
        with _zip.ZipFile(produced) as _z:
            _m = _z.read("3D/3dmodel.model").decode("utf-8")
    except Exception as e:
        print("ERROR readback open 3mf: %s" % e)
        return 1

    def _decode_nibble(h):
        # Bambu TriangleSelector: hex read backwards, one nibble per node
        nib = [int(c, 16) for c in reversed(h.lower().replace("x", ""))]
        out, i = set(), 0
        while i < len(nib):
            n = nib[i]; i += 1
            if n & 3: continue
            s = n >> 2
            if s == 3:
                if i >= len(nib):
                    out.add(-1); continue   # truncated extended state = invalid
                s = 3 + nib[i]; i += 1
            out.add(s)
        return out

    tri_pat = _re.compile(r'<triangle[^>]*paint_color="([^"]*)"[^>]*/>', _re.S)
    tris = tri_pat.findall(_m)

    ok = False
    detail = ""
    n_chk = 0
    n_bad = 0
    for i, code in enumerate(tris):
        if code == "" or i >= len(code_arr):
            continue
        actual = _decode_nibble(code)
        expected = {int(code_arr[i])}
        n_chk += 1
        if actual != expected:
            n_bad += 1
            if n_bad == 1:
                detail = "tri %d expected %s actual %s" % (i, sorted(expected), sorted(actual))
    if n_chk == 0:
        detail = "no painted triangles read back (n_tri=%d)" % n_tri
    elif n_bad == 0:
        ok = True
        detail = "all %d triangles match paint.npz" % n_chk
    else:
        detail = "%d/%d mismatch: %s" % (n_bad, n_chk, detail)
    print("readback: %s" % detail)
    if not ok:
        print("ERROR readback mismatch")
        return 1

    # ---- copy to work dir ----
    dst = os.path.join(work_dir, "MTOrnament_paint_test X2D.3mf")
    shutil.copyfile(produced, dst)
    print("wrote %s" % dst)
    print("EXPORT OK")
    return 0


def align(a):
    import json
    from PIL import Image

    work_dir = a.work
    if _beige_gate(work_dir):
        return 1
    npz = np.load(os.path.join(work_dir, "mesh.npz"))
    V = npz["V"]; F = npz["F"]; N = npz["N"]

    # image dims + foreground bbox
    lab = np.asarray(Image.open(os.path.join(work_dir, "labels.png")).convert("L"))
    h, w = lab.shape
    fg = lab != 0
    ys, xs = np.nonzero(fg)
    img_x0, img_x1 = int(xs.min()), int(xs.max())
    img_y0, img_y1 = int(ys.min()), int(ys.max())
    img_w = img_x1 - img_x0 + 1
    img_h = img_y1 - img_y0 + 1

    # front silhouette: rasterize tris with N.z > 0, projected into image fg bbox window
    front = N[:, 2] > 0
    fi = np.nonzero(front)[0]
    P = V[F[fi]]                       # (n,3,3)
    px = P[:, :, 0]; py = P[:, :, 1]
    minx = float(px.min()); maxx = float(px.max())
    miny = float(py.min()); maxy = float(py.max())
    if maxx - minx < 1e-9 or maxy - miny < 1e-9:
        raise RuntimeError("degenerate mesh bbox in x/y")
    # map into the image fg bbox window (not the full canvas)
    fw = img_x1 - img_x0 + 1
    fh = img_y1 - img_y0 + 1
    u = (px - minx) / (maxx - minx) * (fw - 1)
    v = (1.0 - (py - miny) / (maxy - miny)) * (fh - 1)   # v=0 at top of fg window

    # rasterize: per-tri bbox scan, barycentric test in fg-window pixel space
    sil = np.zeros((fh, fw), dtype=bool)
    ux = u; vv = v
    x0 = ux.min(axis=1).astype(int); x1 = ux.max(axis=1).astype(int)
    y0 = vv.min(axis=1).astype(int); y1 = vv.max(axis=1).astype(int)
    x0 = np.clip(x0, 0, fw - 1); x1 = np.clip(x1, 0, fw - 1)
    y0 = np.clip(y0, 0, fh - 1); y1 = np.clip(y1, 0, fh - 1)
    # edge functions in uv pixel space
    # per-triangle span fill (vectorized over rows per tri)
    rows_total = y1 - y0 + 1
    order = np.argsort(rows_total, kind="stable")
    for i in order:
        ry0 = y0[i]; ry1 = y1[i]; rx0 = x0[i]; rx1 = x1[i]
        if ry1 < ry0 or rx1 < rx0:
            continue
        # sample grid rows ry0..ry1 at int x
        gy, gx = np.mgrid[ry0:ry1+1, rx0:rx1+1]
        # barycentric via signed areas
        P0 = np.array([ux[i,0], vv[i,0]]); P1 = np.array([ux[i,1], vv[i,1]]); P2 = np.array([ux[i,2], vv[i,2]])
        dA = (P1[1]-P0[1])*(P2[0]-P0[0]) - (P1[0]-P0[0])*(P2[1]-P0[1])
        if abs(dA) < 1e-12:
            continue
        pxg = gx.astype(np.float64); pyg = gy.astype(np.float64)
        w0 = ((P1[1]-P0[1])*(pxg-P0[0]) - (P1[0]-P0[0])*(pyg-P0[1])) / dA
        w1 = ((P2[1]-P1[1])*(pxg-P1[0]) - (P2[0]-P1[0])*(pyg-P1[1])) / dA
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        sil[ry0:ry1+1, rx0:rx1+1][inside] = True

    # scale from bboxes: mesh mm vs image px
    sx = (maxx - minx) / img_w   # mm per px (x)
    sy = (maxy - miny) / img_h   # mm per px (y)

    # silhouette bbox in image px
    s_ys, s_xs = np.nonzero(sil)
    s_x0, s_x1 = int(s_xs.min()), int(s_xs.max())
    s_y0, s_y1 = int(s_ys.min()), int(s_ys.max())
    s_w = s_x1 - s_x0 + 1
    s_h = s_y1 - s_y0 + 1

    # align sil bbox to fg bbox: offset = shift sil so its bbox matches fg bbox
    ox = (img_x0 - s_x0) * sx  # mm offset in x
    oy = (img_y0 - s_y0) * sy  # mm offset in y (down = -y in mesh? mesh y up, image y down; handled via v already)

    # paste sil (fh,fw) back into full canvas (h,w) for IoU
    sil_full = np.zeros((h, w), dtype=bool)
    sil_full[img_y0:img_y0+fh, img_x0:img_x0+fw] = sil
    # IoU
    inter = np.count_nonzero(sil_full & fg)
    union = np.count_nonzero(sil_full | fg)
    iou = inter / union if union else 0.0

    # overlay
    try:
        base = Image.open(os.path.join(work_dir, "labels_preview.png")).convert("RGB")
    except Exception:
        base = Image.new("RGB", (w, h), (255, 255, 255))
    ov = np.asarray(base).copy()
    # paint silhouette outline (edge of sil) in red
    nsil = ~sil
    touch = nsil | np.roll(nsil, 1, axis=0) | np.roll(nsil, -1, axis=0) | np.roll(nsil, 1, axis=1) | np.roll(nsil, -1, axis=1)
    outline = sil & touch
    ovf = ov[img_y0:img_y0+fh, img_x0:img_x0+fw]
    ovf[outline] = [255, 0, 0]
    Image.fromarray(ov).save(os.path.join(work_dir, "align_overlay.png"))

    out = {
        "scale_mm_per_px": [float(sx), float(sy)],
        "offset_mm": [float(ox), float(oy)],
        "iou": float(iou),
        "mesh_bbox_mm": [minx, maxx, miny, maxy],
        "image_bbox_px": [img_x0, img_x1, img_y0, img_y1],
    }
    with open(os.path.join(work_dir, "align.json"), "w") as fh:
        json.dump(out, fh, indent=2)

    print("mesh bbox mm: x=[%.3f, %.3f] (w=%.3f)  y=[%.3f, %.3f] (h=%.3f)" % (minx, maxx, maxx-minx, miny, maxy, maxy-miny))
    print("image bbox px: x=[%d, %d] (w=%d)  y=[%d, %d] (h=%d)" % (img_x0, img_x1, img_w, img_y0, img_y1, img_h))
    print("scale: x=%.6f mm/px  y=%.6f mm/px" % (sx, sy))
    print("offset: x=%.3f mm  y=%.3f mm" % (ox, oy))
    print("IoU = %.4f" % iou)
    if iou >= 0.95:
        print("ALIGN OK")
        return 0
    else:
        print("ALIGN FAIL: IoU %.4f < 0.95" % iou)
        return 1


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

    p3 = sub.add_parser("align", help="fit mesh silhouette to image fg (bbox scale+offset, IoU gate)")
    p3.add_argument("--work", required=True)
    p3.set_defaults(fn=align)

    p4 = sub.add_parser("auto", help="depth-0 auto-paint (centroid label / Gold back)")
    p4.add_argument("--work", required=True)
    p4.set_defaults(fn=auto)

    p5 = sub.add_parser("export", help="build seed 3MF, convert to X2D, check, readback")
    p5.add_argument("--work", required=True)
    p5.set_defaults(fn=export)

    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
