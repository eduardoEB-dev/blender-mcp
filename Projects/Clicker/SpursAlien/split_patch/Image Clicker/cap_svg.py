"""--cap-svg-top / --cap-svg-bottom: SVG layer set (SVG Creation output, one <Name>_<Color>.svg per color + layers.json)
-> one clean color partition of the cap disc in the cap XY frame (mm, x right, y up; canvas centered on the cap XY bbox center).
The SVG canvas = the cap's full XY extent (cap_mm x cap_mm), centered on the cap. Bottom set = seen THROUGH from the top.
Writes <work>/cap_svg_<side>.npz:  label raster (uint8 slot, 0 = none) + boundary lines (for the Blender knife cut)."""
import json, os, re
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString
from shapely import make_valid
from shapely.ops import unary_union, linemerge

PPM = 100          # label raster px per mm (0.01 mm)


def _bez3(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return list((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)


def _bez2(p0, p1, p2, n=6):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return list((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2)


def _rings(txt):
    rings = []
    for d in re.findall(r'\sd="([^"]+)"', txt):
        toks = re.findall(r'[MCLQZ]|-?[\d.]+(?:e-?\d+)?', d); i = 0; cur = None; ring = []
        while i < len(toks):
            c = toks[i]; i += 1
            if c == "M":
                if len(ring) > 2: rings.append(np.array(ring))
                cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring = [cur]
            elif c in "CQL":
                k = {"C": 3, "Q": 2, "L": 1}[c]
                while i < len(toks) and toks[i] not in "MCLQZ":
                    p = [np.array([float(toks[i + 2 * j]), float(toks[i + 2 * j + 1])]) for j in range(k)]; i += 2 * k
                    ring.extend(_bez3(cur, *p) if k == 3 else _bez2(cur, *p) if k == 2 else p); cur = p[-1]
            elif c == "Z":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = []
        if len(ring) > 2: rings.append(np.array(ring))
    return rings


def load_set(path):
    """folder with layers.json (or any one SVG of the set) -> {color: svg file}, viewBox w/h"""
    d = path if os.path.isdir(path) else os.path.dirname(path)
    lj = os.path.join(d, "layers.json")
    if not os.path.isfile(lj): raise SystemExit(f"ERROR: cap svg {path}: no layers.json beside it (give the SVG Creation Final\\<Name> folder)")
    L = json.load(open(lj)); vb = L["viewBox"]
    return {l["color"]: os.path.join(d, l["file"]) for l in L["layers"]}, float(vb[2]), float(vb[3])


def _polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)]


def build(path, fil, size_mm, out_npz, side, center=(0.0, 0.0)):
    """-> printable summary; writes out_npz with lab (uint8 HxW), ppm, half, lines (concatenated, with seg index)."""
    files, vw, vh = load_set(path)
    bad = [c for c in files if c not in fil]
    if bad: raise SystemExit(f"ERROR: --cap-svg-{side}: colors {bad} are not filaments of this build {fil} (rename the layers or use --colors)")
    W = H = float(size_mm); sx, sy = W / vw, H / vh; cx, cy = float(center[0]), float(center[1])
    shp = {}
    for c, f in files.items():
        g = None
        for r in _rings(open(f, encoding="utf-8").read()):
            q = np.c_[r[:, 0] * sx - W / 2 + cx, H / 2 - r[:, 1] * sy + cy]
            p = make_valid(Polygon(q)); g = p if g is None else g.symmetric_difference(p)
        if g is not None and not g.is_empty: shp[c] = g.buffer(0)
    if not shp: raise SystemExit(f"ERROR: --cap-svg-{side} {path}: no filled shapes")
    # one partition: smallest colors first (thin lines keep their width), each grown 0.03 mm to close trace gaps
    order = sorted(shp, key=lambda c: shp[c].area); taken = None; part = {}
    for c in order:
        g = shp[c].buffer(0.03)
        if taken is not None: g = g.difference(taken)
        g = unary_union([p for p in _polys(g) if p.area > 0.002])
        part[c] = g; taken = g if taken is None else taken.union(g)
    # label raster (cap frame), uncovered px inside the art -> nearest color
    n = int(round(W * PPM)); lab = np.zeros((n, n), np.uint8)
    def px(xy): return [((x - cx + W / 2) * PPM, (H / 2 - y + cy) * PPM) for x, y in xy]
    def mask(g):                                       # one polygon at a time: a ring's hole must not erase what is inside it
        out = np.zeros((n, n), bool)
        for p in _polys(g):
            m = Image.new("L", (n, n), 0); dr = ImageDraw.Draw(m)
            dr.polygon(px(p.exterior.coords), fill=1)
            for h in p.interiors: dr.polygon(px(h.coords), fill=0)
            out |= np.array(m, bool)
        return out
    for c, g in part.items(): lab[mask(g) & (lab == 0)] = fil.index(c) + 1
    sil = unary_union(list(part.values())).buffer(0.05).buffer(-0.05)
    inside = mask(sil); gap = inside & (lab == 0)
    if gap.any():
        from scipy.ndimage import distance_transform_edt
        _, (iy, ix) = distance_transform_edt(lab == 0, return_indices=True)
        lab[gap] = lab[iy[gap], ix[gap]]
    # knife lines = all region boundaries, shared edges once, simplified 0.005 mm
    bl = unary_union([p.boundary for g in part.values() for p in _polys(g)])
    bl = linemerge(bl) if not isinstance(bl, LineString) else bl
    segs = [np.asarray(l.simplify(0.005).coords) for l in (bl.geoms if hasattr(bl, "geoms") else [bl])]
    segs = [s for s in segs if len(s) > 1]
    pts = np.concatenate(segs); idx = np.repeat(np.arange(len(segs)), [len(s) for s in segs])
    np.savez_compressed(out_npz, lab=lab, ppm=PPM, half=W / 2, cx=cx, cy=cy, pts=pts, idx=idx)
    area = {c: round(sum(p.area for p in _polys(g)), 1) for c, g in part.items()}
    return (f"cap svg {side}: '{os.path.basename(os.path.dirname(files[order[0]]))}' {len(part)} colors "
            + ", ".join(f"{c} {a} mm2" for c, a in area.items()) + f"; knife {len(pts) - len(segs)} segments, gap px filled {int(gap.sum())}")
