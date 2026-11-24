"""Papel picado SVG -> 2D panel face profile (mm) w/ bridges for floating islands -> JSON.
Run w/ system Python (needs shapely): python papel_profile.py [svg] [out.json]
Output read by build_design_panel.py (Blender), which extrudes it + cuts sockets.
Coords: x right, z up, panel origin bottom-left. SVG: filled = solid, even-odd holes = cut.
"""
import json
import math
import os
import re
import sys

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ALTAR = os.path.dirname(HERE)

# --- panel (mm), keep in sync w/ build_design_panel.py ---
PANEL_W = 127.0
PANEL_H = 127.0
SOCK_INSET_Z = 12.0
TWIST_R = 10.1         # twist pocket radius (build_design_panel.py)

# --- design (mm) ---
SVG = os.path.join(ALTAR, "Images", "PapelPicado", "Papel2_rect_v1.svg")
DESIGN_MARGIN = 3.0      # side + bottom margin; keeps SVG aspect, fit to width
SOCK_CLEAR = 2.0         # min gap between design top + socket pocket bottom
BRIDGE_W = 1.2           # bridge width (3 x 0.4 nozzle lines)
BRIDGE_OVERLAP = 0.4     # bridge extends this far into island + anchor
BRIDGE_2ND_AREA = 12.0   # islands >= this (mm^2) get 2nd bridge from far side
CORNER_BRIDGE_AREA = 500.0   # islands >= this (mm^2, e.g. skull band) get 4 symmetric corner bridges
CORNER_REACH = 3.0       # corner bar reach outward past island side (crosses side channel)
CORNER_IN = 2.0          # corner bar reach inward past island side (covers angled tips)
FLUSH_TOL = 0.05         # island edge within this of flush line = already flush
MIN_FEATURE = 0.05       # drop slivers smaller than this (mm^2)
# cut regions containing these points are left solid (blank space for insert design)
# (u, v) = fraction of design width from left, height from bottom
FILL_SEEDS = [(0.184, 0.531), (0.502, 0.531), (0.817, 0.531)]   # 3 skulls (Papel2_rect_v1)
# insert design centered in each filled region (filled = cut), fit inside region bbox minus margin
INSERT_SVG = os.path.join(ALTAR, "Images", "PapelPicado", "Skull_simple_v1.svg")   # None = leave blank; made by skull_simple.py
INSERT_MARGIN = 1.0
INSERT_GROW = 0.0        # widen insert cut lines per side (thin SVG lines < nozzle width)
# swap SVG elements: cut region enclosing seed (u, v fractions of design frame) filled solid,
# replaced by HOLES of a cut-out SVG (filled = paper, holes = cuts), fit to old region, centered
TULIP_GROW = 0.10
# entry: (seed, svg, mode, grow). mode "holes": cut-out SVG (filled = paper, holes = cut);
# "fill": filled shapes = cut. grow = widen cut per side (mm) for thin SVG lines.
REPLACE = [((0.3876, 0.4332), os.path.join(ALTAR, "Images", "PapelPicado", "Flower_cutout.svg"), "holes", 0.0),  # middle-cell left flower
           (dict(box=(44.3, 50.5, 55.2, 70.6)),   # all old fern pieces (one leaf was separate + hid under new fern)
            os.path.join(ALTAR, "Images", "PapelPicado", "Fern_v6.svg"), "fill", 0.10),     # middle-cell left fern (GIMP v6: tapered leaves)
           # dict form: box = remove cut parts fully inside; clip = also remove cut inside polygon (parts merged w/
           # other cuts); place = (x centre, z bottom, height) explicit; flip = mirror horizontally
           (dict(box=(10.0, 37.3, 17.8, 55.3), clip=[(10.5, 37.3), (18.2, 37.3), (18.2, 46.3), (17.25, 46.3), (17.25, 48.2), (10.5, 48.2)],
                 place=(15.0, 38.2, 13.5), flip=True),
            os.path.join(ALTAR, "Images", "PapelPicado", "Tulip_v1.svg"), "fill", TULIP_GROW),   # left-cell left plant (stem merged w/ side channel)
           (dict(box=(33.2, 37.0, 41.0, 55.6), place=(35.6, 38.2, 13.5), flip=False),
            os.path.join(ALTAR, "Images", "PapelPicado", "Tulip_v1.svg"), "fill", TULIP_GROW)]   # left-cell right plant
REPLACE_MAX_AREA = 400.0  # mm^2: largest enclosing region below this = the element (not band/frame)
STRAIGHT_TOP = 0.4        # band top edge -> one straight line (median z); fill/shave within +-this mm. 0 = off
# rebuild flattened bottom-strip arches: copy neighbor arch (tip-to-tip) over target, union only.
# ((target x0, x1) between teeth tips, shift to source); z window spans strip + arch, below dividers
ARCH_COPY = [((39.75, 43.2), 3.45)]   # arch under left divider (old divider stub flattened it)
ARCH_Z = (34.0, 37.0)
# rebuild damaged scallop strips: ((x0, x1), (z0, z1) target, dz source shift) -> strip replaced by copy from z+dz
STRIP_COPY = [((8.6, 10.9), (39.15, 48.65), 9.5),    # left side channel: scallops flattened where old plant stem merged
              ((8.6, 10.9), (37.6, 39.15), 18.9)]
# remove small floating islands (solid inside a cut) containing seed (u, v fractions) -> clean cut
CLEAR_ISLANDS = []   # (fern blob now gone w/ fern replaced by Fern_v1.svg)
CLEAR_MAX_AREA = 20.0                # mm^2 safety cap
# trim: polygons (mm, pre-mirror) removed from cut = filled solid. Small manual geometry fixes.
CUT_TRIM = [[(49.35, 64.35), (49.67, 64.35), (49.98, 64.95), (49.35, 64.95)]]   # Fern_v6: inner leaf base nub poking through stem (3rd leaf down)
# replace a leaf w/ a copy of another: remove (mask), copy source blade (mask, trimmed TRIM mm above its
# stem junction src_base), rotate so it points src_base->tip into dst_base->dst_dir, join w/ smooth neck
_FERN_SRC = dict(src=[(45.9, 66.35), (47.7, 66.35), (47.9, 63.5), (46.9, 63.5), (45.95, 65.0)],
                 src_base=(47.75, 63.7), trim=0.7, round=0.25)   # good outer leaf, middle-cell left fern
# fern top (stem centre x ~48.6, 0.55 W; inner leaf R2 below at z 64.4-65.5 kept; good outer leaf kept)
LEAF_CLEAR = [(45.8, 66.32), (46.95, 66.32), (46.95, 65.55), (48.95, 65.5),
              (49.25, 65.4), (49.45, 64.82), (50.0, 65.3), (51.0, 65.68), (52.0, 65.82), (56.0, 66.0),
              (56.0, 71.2), (45.8, 71.2)]   # hooked top leaf + branch cluster w/ bridged blob ("cube")
LEAF_STEM = [(48.33, 65.45), (48.93, 65.45), (48.78, 66.6), (48.42, 66.6)]   # rebuilt tapered stem tip
LEAF_COPY_OFF = [   # superseded: fern replaced by Fern_v1.svg (REPLACE). kept for reference
    dict(_FERN_SRC, mirror=True, scale=0.7, dst_base=(48.82, 66.0), dst_dir=(48.82 + 0.707, 66.0 + 0.707),
         stem=(48.33, 65.5, 48.93, 66.3)),   # inner leaf
    dict(_FERN_SRC, mirror=False, scale=0.8, dst_base=(48.6, 66.55), dst_dir=(48.45, 70.5),
         stem=(48.33, 65.9, 48.85, 66.6), round=0.45),   # terminal leaf
]
LEAF_COPY = []
MIRROR = True            # symmetry: left half of cut mirrored onto right (x = PANEL_W / 2); bridges too
# band cell dividers: replace w/ scallops on BOTH sides, in phase ("8" pairs), copied from the
# band's right side channel; mirrored about panel center. None = keep SVG dividers.
DIVIDER_X = 42.5         # left divider center (right = mirror); None = keep SVG dividers
DIVIDER_W = (1.0, 2.4)   # min / max width: side-channel scallop shape scaled to fit (leaf x 40.5, ferns x 44.5)
DIVIDER_OLD_X = [(40.6, 43.6), (82.6, 87.2)]   # x ranges holding SVG dividers (removed)
DIVIDER_CLEAR = 0.8      # warn if new divider closer than this to another cut
BEZ_SAMPLES = 8          # points per curve segment (smooth edges)
PINCH_FIX = 0.005        # grow solid slightly -> holes touching at a point separate (manifold mesh)


def arc_pts(x1, y1, rx, ry, phi, fa, fs, x2, y2, n_per_rad=8):
    """SVG elliptical arc (endpoint form) -> sampled points after (x1, y1), ending at (x2, y2)."""
    if rx == 0 or ry == 0 or (x1, y1) == (x2, y2):
        return [(x2, y2)]
    rx, ry = abs(rx), abs(ry)
    c, s_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = c * dx + s_ * dy, -s_ * dx + c * dy
    lam = xp * xp / (rx * rx) + yp * yp / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * yp * yp - ry * ry * xp * xp
    co = math.sqrt(max(0.0, num / (rx * rx * yp * yp + ry * ry * xp * xp)))
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * yp / ry, -co * ry * xp / rx
    cx, cy = c * cxp - s_ * cyp + (x1 + x2) / 2, s_ * cxp + c * cyp + (y1 + y2) / 2
    ang = lambda ux, uy, vx, vy: math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = ang(1, 0, (xp - cxp) / rx, (yp - cyp) / ry)
    dt = ang((xp - cxp) / rx, (yp - cyp) / ry, (-xp - cxp) / rx, (-yp - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    n = max(2, int(abs(dt) * n_per_rad * 4))
    out = []
    for k in range(1, n + 1):
        t = t1 + dt * k / n
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        out.append((c * ex - s_ * ey + cx, s_ * ex + c * ey + cy))
    out[-1] = (x2, y2)
    return out


def svg_rings(path):
    """Parse SVG paths (absolute M/L/C/A/Z, commas ok, translate) -> closed rings in svg units
    relative to viewBox origin, + viewBox w, h."""
    s = open(path, encoding="utf-8").read()
    vb = [float(v) for v in re.split(r"[\s,]+", re.search(r'viewBox="([^"]+)"', s).group(1).strip())]
    ox, oy = vb[0], vb[1]
    rings = []
    for tag in re.finditer(r"<path\s[^>]*>", s):
        t = tag.group(0)
        d = re.search(r'\sd="([^"]*)"', t).group(1)
        tr = re.search(r'transform="translate\(([-\d.]+)[\s,]+([-\d.]+)\)"', t)
        tx, ty = (float(tr.group(1)), float(tr.group(2))) if tr else (0.0, 0.0)
        tx, ty = tx - ox, ty - oy
        toks = re.findall(r"[MCQLAZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
        cur, cmd, i = [], None, 0
        while i < len(toks):
            if toks[i] in "MCQLAZ":
                cmd = toks[i]
                i += 1
            if cmd == "Z":
                if len(cur) > 2:
                    rings.append(cur)
                cur, cmd = [], None
                continue
            n = {"C": 6, "A": 7, "Q": 4}.get(cmd, 2)
            v = [float(t) for t in toks[i:i + n]]
            i += n
            if cmd == "M":
                if len(cur) > 2:
                    rings.append(cur)
                cur = [(v[0] + tx, v[1] + ty)]
                cmd = "L"
                continue
            x0, y0 = cur[-1][0] - tx, cur[-1][1] - ty
            if cmd == "C":
                for k in range(1, BEZ_SAMPLES):
                    t = k / BEZ_SAMPLES
                    a, b, c, dd = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
                    cur.append((a * x0 + b * v[0] + c * v[2] + dd * v[4] + tx,
                                a * y0 + b * v[1] + c * v[3] + dd * v[5] + ty))
            if cmd == "Q":
                for k in range(1, BEZ_SAMPLES):
                    t = k / BEZ_SAMPLES
                    cur.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * v[0] + t * t * v[2] + tx,
                                (1 - t) ** 2 * y0 + 2 * (1 - t) * t * v[1] + t * t * v[3] + ty))
            if cmd == "A":
                cur += [(x + tx, y + ty) for x, y in arc_pts(x0, y0, *v)][:-1]
            cur.append((v[-2] + tx, v[-1] + ty))
        if len(cur) > 2:
            rings.append(cur)
    return rings, vb[2], vb[3]


def svg_solid(path, x0, z0, w=None, h=None):
    """SVG filled area (even-odd) as shapely geom, scaled to width w or height h, bottom-left at (x0, z0)."""
    rings, vw, vh = svg_rings(path)
    sc = w / vw if w else h / vh
    g = Polygon()
    for r in rings:
        g = g.symmetric_difference(Polygon([(x0 + u * sc, z0 + (vh - v) * sc) for u, v in r]).buffer(0))
    return g, vw * sc, vh * sc


def parts_any(g):
    return [p for p in getattr(g, "geoms", [g]) if not p.is_empty]


def parts(g):
    return [p for p in getattr(g, "geoms", [g]) if p.area > MIN_FEATURE]


def bridge(a, b):
    """Bar from a to b (Points), extended BRIDGE_OVERLAP each end, flat caps."""
    line = LineString([a, b])
    L = max(line.length, 1e-6)
    f = (L + 2 * BRIDGE_OVERLAP) / L
    return affinity.scale(line, xfact=f, yfact=f, origin=line.centroid).buffer(BRIDGE_W / 2, cap_style="flat")


def corner_bridges(isl):
    """Square, mirror-symmetric corner ends for a big floating island (skull band).
    Per corner: trim island tip beyond shared flush line, add bar flush w/ that line from outer
    solid (CORNER_REACH out) to x_in (CORNER_IN past island side, clears angled tips).
    Flush lines = mean of island top/bottom at x_in + its mirror -> identical on all 4 corners.
    Returns (bars, trim)."""
    E = Polygon(isl.exterior)
    xl = isl.bounds[0] + CORNER_IN
    xr = PANEL_W - xl                                   # mirror about panel center

    def span(x):
        g = LineString([(x, 0), (x, PANEL_H)]).intersection(E)
        return g.bounds[1], g.bounds[3]

    z_top = (span(xl)[1] + span(xr)[1]) / 2
    z_bot = (span(xl)[0] + span(xr)[0]) / 2
    xo_l, xo_r = isl.bounds[0] - CORNER_REACH, PANEL_W - (isl.bounds[0] - CORNER_REACH)

    def meet(x_nom, z, top):
        """x where island edge crosses flush line z, nearest x_nom -> bar ends exactly on edge (no step).
        Edge already on line at x_nom (within FLUSH_TOL) -> keep x_nom."""
        if abs(span(x_nom)[1 if top else 0] - z) < FLUSH_TOL:
            return x_nom
        hit = LineString([(x_nom - CORNER_IN, z), (x_nom + CORNER_IN, z)]).intersection(E.exterior)
        xs = [g.x for g in getattr(hit, "geoms", [hit]) if not g.is_empty and g.geom_type == "Point"]
        return min(xs, key=lambda x: abs(x - x_nom)) if xs else x_nom

    bars, trim = [], []
    for xo, xn in ((xo_l, xl), (xo_r, xr)):
        for z, top in ((z_top, True), (z_bot, False)):
            xi = meet(xn, z, top)
            xa, xb = sorted((xo, xi))
            zb, zt = (z - BRIDGE_W, z) if top else (z, z + BRIDGE_W)
            bars.append(box(xa, zb, xb, zt))
            trim.append(box(xa, z, xb, z + 5) if top else box(xa, z - 5, xb, z))   # tip past line
            print(f"  corner {'T' if top else 'B'}{'L' if xo < PANEL_W / 2 else 'R'}: "
                  f"bar x {xa:.2f}..{xb:.2f}, z {zb:.2f}..{zt:.2f}")
    print(f"corner bridges: top z {z_top:.2f}, bottom z {z_bot:.2f}")
    return bars, unary_union(trim)


def copy_leaf(cut, src_cut, stem_cut, src, src_base, dst_base, dst_dir, stem, trim, round, scale=1.0, mirror=False):
    """Add copy of leaf `src` (from src_cut; largest piece, trimmed `trim` mm above its stem junction src_base
    along its axis), optionally mirrored + scaled, rotated+moved src_base -> dst_base pointing at dst_dir.
    Neck = hull(stem top in `stem` box + blade base); joint fillets added (union only, no seams)."""
    leaf = max(parts(src_cut.intersection(Polygon(src))), key=lambda g: g.area)
    bx, bz = src_base
    tip = max(leaf.exterior.coords, key=lambda c: math.dist(c, src_base))
    L = math.dist(src_base, tip)
    ux, uz = (tip[0] - bx) / L, (tip[1] - bz) / L
    far = 10.0
    half = Polygon([(bx + ux * trim - uz * far, bz + uz * trim + ux * far), (bx + ux * trim + uz * far, bz + uz * trim - ux * far),
                    (bx + ux * far + uz * far, bz + uz * far - ux * far), (bx + ux * far - uz * far, bz + uz * far + ux * far)])
    blade = max(parts(leaf.intersection(half)), key=lambda g: g.area)
    pt = Point(bx + ux * trim, bz + uz * trim)
    if mirror:
        blade, pt, ux = affinity.scale(blade, -1, 1, origin=src_base), affinity.scale(pt, -1, 1, origin=src_base), -ux
    blade, pt = affinity.scale(blade, scale, scale, origin=src_base), affinity.scale(pt, scale, scale, origin=src_base)
    ang = math.degrees(math.atan2(dst_dir[1] - dst_base[1], dst_dir[0] - dst_base[0]) - math.atan2(uz, ux))
    move = lambda g: affinity.translate(affinity.rotate(g, ang, origin=src_base), dst_base[0] - bx, dst_base[1] - bz)
    new, neck_pt = move(blade), move(pt)
    neck = unary_union([stem_cut.intersection(box(*stem)), new.intersection(neck_pt.buffer(0.45 * scale))]).convex_hull
    out = unary_union([cut, new, neck])
    zone = Point(dst_base).buffer(1.0)
    out = out.union(out.intersection(zone).buffer(round).buffer(-round))   # add fillets only (no seam)
    print(f"leaf copy: {'mirrored ' if mirror else ''}x{scale} blade {(L - trim) * scale:.2f} mm at {dst_base}, rot {ang:.1f} deg")
    return out


def mirror_half(g):
    """Left half (x <= PANEL_W / 2) + its mirror -> exactly symmetric."""
    cx = PANEL_W / 2
    left = g.intersection(box(0, 0, cx, PANEL_H))
    return unary_union([left, affinity.scale(left, -1, 1, origin=(cx, 0))]).buffer(0)


def band_island(cut):
    face = box(0, 0, PANEL_W, PANEL_H).difference(cut)
    return max((p for p in parts(face) if p.bounds[2] > PANEL_W * 0.8 and p.bounds[0] > 4), key=lambda p: p.area)


def straighten_band_top(cut):
    """Band top edge = straight line at median edge z across band (SVG edge wobbles + steps)."""
    import numpy as np
    band = band_island(cut)
    E = Polygon(band.exterior)
    x0, _, x1, _ = band.bounds
    xs = np.arange(x0 + 3, x1 - 3, 0.25)
    zs = [LineString([(x, 0), (x, PANEL_H)]).intersection(E).bounds[3] for x in xs]
    zt = float(np.median(zs))
    d = STRAIGHT_TOP
    cut = cut.difference(box(x0, zt - d, x1, zt))      # fill dips below line
    cut = cut.union(box(x0, zt, x1, zt + d))           # shave bumps above line (channel above)
    print(f"band top: straight at z {zt:.3f} (edge was {min(zs):.2f}..{max(zs):.2f}), x {x0:.2f}..{x1:.2f}")
    return cut


def scallop_dividers(cut):
    """Replace band dividers. Profile = band's right side channel: straight outer edge Xo,
    scalloped island edge s(z) -> depth d(z) = Xo - s(z). Divider half-width = d(z) - core/2
    (core = min channel width) on both sides of center -> scallops face both cells in phase,
    narrowest = side channel narrowest. Bottom opens into bottom strip (like SVG), top as SVG."""
    import numpy as np
    face = box(0, 0, PANEL_W, PANEL_H).difference(cut)
    band = max((p for p in parts(face) if p.bounds[2] > PANEL_W * 0.8 and p.bounds[0] > 4),
               key=lambda p: p.area)                       # band island (floating, pre-bridge)
    E = Polygon(band.exterior)
    frame_hole = max(parts(cut), key=lambda p: p.area)     # holds side channels, strips, dividers
    # old dividers = frame-hole parts inside DIVIDER_OLD_X, above bottom strip
    z_lo = band.bounds[1] + 1.5                            # above bottom-strip teeth
    z_hi = band.bounds[3] - 0.3                            # stay below band top (top strip above)
    old = unary_union([frame_hole.intersection(box(a, z_lo, b, z_hi)) for a, b in DIVIDER_OLD_X])
    z_top = max(g.bounds[3] for g in parts(old))
    cut = cut.difference(old)
    E2 = Polygon(band_island(cut).exterior)                # band w/ old dividers filled
    # right side channel profile
    zs = np.arange(band.bounds[1], z_top + 0.05, 0.05)
    s_edge = np.array([LineString([(PANEL_W / 2, z), (PANEL_W, z)]).intersection(E).bounds[2] for z in zs])
    mid = LineString([(s_edge.max() + 0.05, zs[len(zs) // 2]), (PANEL_W, zs[len(zs) // 2])]).intersection(face)
    xo = min(g.bounds[0] for g in getattr(mid, "geoms", [mid]))
    d = xo - s_edge
    w0, w1 = DIVIDER_W                                     # same scallop shape + phase, scaled depth
    half = w0 / 2 + (d - d.min()) / (d.max() - d.min()) * (w1 - w0) / 2
    new = []
    for xc in ((DIVIDER_X,) if MIRROR else (DIVIDER_X, PANEL_W - DIVIDER_X)):   # MIRROR makes right
        left = [(xc - h, z) for h, z in zip(half, zs)]
        right = [(xc + h, z) for h, z in zip(half, zs)]
        core = w0 / 2
        # bottom connector = same solid gap as top (band top edge - divider top), above the
        # highest point of band bottom edge under divider -> divider closed both ends
        gap = band.bounds[3] - z_top
        z_edge = max(LineString([(x, 0), (x, z_top)]).intersection(E2).bounds[1]   # arch apex near divider
                     for x in np.linspace(xc - 3, xc + 3, 121))
        z_bot = z_edge + gap
        div = Polygon(left + right[::-1]).buffer(0).intersection(box(0, z_bot, PANEL_W, z_top))
        print(f"  divider x {xc:.2f}: z {z_bot:.2f}..{z_top:.2f}, connectors {gap:.2f} mm top + bottom "
              f"(bottom edge max z {z_edge:.2f})")
        others = [g for g in parts(cut) if g.distance(div) < DIVIDER_CLEAR and not g.intersects(div)]
        if others:
            print(f"  WARN divider x {xc:.1f}: {len(others)} cut(s) within {DIVIDER_CLEAR} mm: "
                  f"{[[round(v, 1) for v in g.bounds] for g in others]}")
        hits = [g for g in parts(cut) if g.intersects(div) and g.area < frame_hole.area * 0.5]
        if hits:
            print(f"  WARN divider x {xc:.1f} overlaps {len(hits)} cut(s): {[[round(v, 1) for v in g.bounds] for g in hits]}")
        new.append(div)
    print(f"dividers: x {DIVIDER_X:.2f} / {PANEL_W - DIVIDER_X:.2f}, width {2 * half.min():.2f}..{2 * half.max():.2f} mm, "
          f"z {z_lo:.2f}..{z_top:.2f} (scallops from side channel, xo {xo:.2f})")
    return unary_union([cut] + new)


def build_profile(svg):
    rings, vw, vh = svg_rings(svg)
    sc = (PANEL_W - 2 * DESIGN_MARGIN) / vw
    top = DESIGN_MARGIN + vh * sc
    limit = PANEL_H - SOCK_INSET_Z - TWIST_R - SOCK_CLEAR
    if top > limit:
        raise ValueError(f"design too tall: top {top:.1f} > {limit:.1f}")

    # even-odd: XOR all rings; frame ring (full viewBox) included -> result = solid
    solid, _, _ = svg_solid(svg, DESIGN_MARGIN, DESIGN_MARGIN, w=PANEL_W - 2 * DESIGN_MARGIN)
    frame = box(DESIGN_MARGIN, DESIGN_MARGIN, PANEL_W - DESIGN_MARGIN, top)
    cut = frame.difference(solid)                      # area removed from panel
    regions = []
    for u, v in FILL_SEEDS:   # smallest cut region whose outline encloses seed
        x, z = DESIGN_MARGIN + u * vw * sc, DESIGN_MARGIN + v * vh * sc
        hits = [Polygon(p.exterior) for p in parts(cut) if Polygon(p.exterior).contains(Point(x, z))]
        if hits:
            p = min(hits, key=lambda h: h.area)
            cut = cut.difference(p.buffer(0.01))
            regions.append(p)
            print(f"filled solid at ({x:.1f}, {z:.1f}): bounds {[round(v, 1) for v in p.bounds]}")
    if INSERT_SVG and regions:   # same size in every region = largest that fits all
        _, iw, ih = svg_rings(INSERT_SVG)
        h = min(min(r.bounds[3] - r.bounds[1] - 2 * INSERT_MARGIN,
                    (r.bounds[2] - r.bounds[0] - 2 * INSERT_MARGIN) * ih / iw) for r in regions)
        w = h * iw / ih
        for r in regions:
            bx0, bz0, bx1, bz1 = r.bounds
            cx = (bx0 + bx1) / 2
            if MIRROR and bx0 < PANEL_W / 2 < bx1:     # straddles mirror axis -> centre exactly on it
                cx = PANEL_W / 2
            ins, _, _ = svg_solid(INSERT_SVG, cx - w / 2, (bz0 + bz1 - h) / 2, h=h)
            cut = cut.union(ins.buffer(INSERT_GROW).intersection(r))
        print(f"insert {os.path.basename(INSERT_SVG)}: {w:.1f} x {h:.1f} mm x {len(regions)}, lines +{2 * INSERT_GROW} mm")
    for where, rsvg, mode, grow in REPLACE:
        place, flip = None, False
        if isinstance(where, dict):                      # box (+ clip): every cut part fully inside
            bx = box(*where["box"])
            inside = [Polygon(p.exterior) for p in parts(cut) if bx.contains(p)]
            if where.get("clip"):
                inside.append(cut.intersection(Polygon(where["clip"])))
            if not inside:
                print(f"  WARN replace: no cut parts inside {where['box']}")
                continue
            old = unary_union(inside)
            x, z = old.centroid.x, old.centroid.y
            place, flip = where.get("place"), where.get("flip", False)
        else:
            u, v = where
            x, z = DESIGN_MARGIN + u * vw * sc, DESIGN_MARGIN + v * vh * sc
            hits = [Polygon(p.exterior) for p in parts(cut) if Polygon(p.exterior).contains(Point(x, z))]
            if not hits:
                print(f"  WARN replace: no cut region at ({x:.1f}, {z:.1f})")
                continue
            hits = [h for h in hits if h.area < REPLACE_MAX_AREA] or hits
            old = max(hits, key=lambda h: h.area)        # whole element (incl. its inner holes/islands)
        cut = cut.difference(old.buffer(0.01))
        if isinstance(where, dict):   # scraps left by clip edges
            near_box = box(*where["box"]).buffer(0.6)
            scraps = [p for p in parts(cut) if p.area < 0.5 and near_box.contains(p)]
            if scraps:
                cut = cut.difference(unary_union([Polygon(p.exterior).buffer(0.01) for p in scraps]))
                print(f"  removed {len(scraps)} scrap(s) near {where['box']}")
        paper, _, _ = svg_solid(rsvg, 0, 0, w=1.0)
        if mode == "fill":
            holes = paper
        else:
            outline = unary_union([Polygon(q.exterior) for q in parts_any(paper)])
            holes = outline.difference(paper)
        if flip:
            holes = affinity.scale(holes, -1, 1, origin=(0, 0))
        hx0, hz0, hx1, hz1 = holes.bounds
        bx0, bz0, bx1, bz1 = old.bounds
        if place:                                        # explicit: centre x, bottom z, height
            pxc, pzb, ph = place
            f = ph / (hz1 - hz0)
            holes = affinity.scale(holes, f, f, origin=(0, 0))
            hx0, hz0, hx1, hz1 = holes.bounds
            holes = affinity.translate(holes, pxc - (hx0 + hx1) / 2, pzb - hz0)
        else:
            f = min((bx1 - bx0) / (hx1 - hx0), (bz1 - bz0) / (hz1 - hz0))   # fit inside old bbox, keep aspect
            holes = affinity.scale(holes, f, f, origin=(0, 0))
            hx0, hz0, hx1, hz1 = holes.bounds
            holes = affinity.translate(holes, (bx0 + bx1) / 2 - (hx0 + hx1) / 2, (bz0 + bz1) / 2 - (hz0 + hz1) / 2)
        if grow:
            holes = holes.buffer(grow)
        near = [g for g in parts(cut) if 0 < g.distance(holes) < 0.8]
        hit = [g for g in parts(cut) if g.intersects(holes)]
        if near or hit:
            print(f"  WARN replace {os.path.basename(rsvg)}: {len(hit)} overlap, {len(near)} within 0.8 mm: "
                  f"{[[round(c, 1) for c in g.bounds] for g in hit + near]}")
        cut = cut.union(holes)
        print(f"replaced region at ({x:.1f}, {z:.1f}) {[round(c, 1) for c in old.bounds]} w/ "
              f"{os.path.basename(rsvg)} {holes.bounds[2] - holes.bounds[0]:.1f} x {holes.bounds[3] - holes.bounds[1]:.1f} mm, {len(parts_any(holes))} cuts")
    if DIVIDER_X:
        cut = scallop_dividers(cut)
    if STRAIGHT_TOP:
        cut = straighten_band_top(cut)
    for t in CUT_TRIM:
        cut = cut.difference(Polygon(t))
    for u, v in CLEAR_ISLANDS:
        x, z = DESIGN_MARGIN + u * vw * sc, DESIGN_MARGIN + v * vh * sc
        face_now = box(0, 0, PANEL_W, PANEL_H).difference(cut)
        hit = [p for p in parts(face_now) if p.contains(Point(x, z)) and p.area < CLEAR_MAX_AREA]
        if not hit:
            print(f"  WARN clear: no small island at ({x:.1f}, {z:.1f})")
        for p in hit:
            cut = cut.union(Polygon(p.exterior).buffer(0.01))
            print(f"cleared island at ({x:.1f}, {z:.1f}): {[round(c, 2) for c in p.bounds]}, {p.area:.2f} mm2")
    if LEAF_COPY:   # clear all targets first, then add copies (copies never clipped by later removals)
        src_cut = cut
        cut = cut.difference(Polygon(LEAF_CLEAR)).union(Polygon(LEAF_STEM))
        stem_cut = cut   # necks built from cleared stem only (not earlier copies)
        for lc in LEAF_COPY:
            cut = copy_leaf(cut, src_cut, stem_cut, **lc)
    for (x0s, x1s), (z0s, z1s), dz in STRIP_COPY:
        tgt = box(x0s, z0s, x1s, z1s)
        src = affinity.translate(cut.intersection(box(x0s, z0s + dz, x1s, z1s + dz)), 0, -dz)
        cut = cut.difference(tgt).union(src)
        print(f"strip x {x0s}..{x1s} z {z0s}..{z1s} <- z {z0s + dz:.2f}..{z1s + dz:.2f}")
    for (a, b), dx in ARCH_COPY:
        src = cut.intersection(box(a + dx, ARCH_Z[0], b + dx, ARCH_Z[1]))
        cut = cut.union(affinity.translate(src, -dx, 0))
        print(f"arch {a:.2f}..{b:.2f}: copied from {a + dx:.2f}..{b + dx:.2f}")
    if MIRROR:
        cut = mirror_half(cut)
    face = box(0, 0, PANEL_W, PANEL_H).difference(cut)

    # bridge floating islands to anchored solid (nearest-first, so chains work)
    comps = parts(face)
    comps.sort(key=lambda p: p.area, reverse=True)
    anchored, floating = comps[0], comps[1:]
    bars, trims = [], []
    n_islands = len(floating)
    while floating:
        dists = [anchored.distance(p) for p in floating]
        k = min(range(len(floating)), key=dists.__getitem__)
        isl = floating.pop(k)
        if isl.area >= CORNER_BRIDGE_AREA:
            new, trim = corner_bridges(isl)
            trim = trim.intersection(isl)          # trim island tips only, never outer solid
            isl = isl.difference(trim)
            trims.append(trim)
            bars += new
            anchored = unary_union([anchored, isl] + new)
            continue
        a, b = nearest_points(isl, anchored)
        new = [bridge(a, b)]
        if isl.area >= BRIDGE_2ND_AREA:            # 2nd bar from island point farthest from 1st
            far = max(isl.exterior.coords, key=lambda c: Point(c).distance(a))
            a2, b2 = nearest_points(Point(far), anchored)
            new.append(bridge(a2, b2))
        bars += new
        anchored = unary_union([anchored, isl] + new)
    # clip bars to design frame so they never poke outside cut area
    face = face.difference(unary_union(trims)) if trims else face
    if MIRROR:   # keep left-half bars, mirror them -> identical bridges both sides
        cx = PANEL_W / 2
        left = [b for b in bars if b.centroid.x <= cx]
        bars = left + [affinity.scale(b, -1, 1, origin=(cx, 0)) for b in left]
    face = unary_union([face] + [b.intersection(frame) for b in bars])
    face = face.buffer(PINCH_FIX, join_style="mitre").intersection(box(0, 0, PANEL_W, PANEL_H))
    out = parts(face)
    print(f"islands {n_islands}, bridges {len(bars)}, pieces after {len(out)}, "
          f"design {PANEL_W - 2 * DESIGN_MARGIN:.1f} x {vh * sc:.1f} mm, z {DESIGN_MARGIN:.1f}..{top:.1f}")
    return out, bars


def main():
    svg = sys.argv[1] if len(sys.argv) > 1 else SVG
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(svg)[0] + ".profile.json"
    polys, bars = build_profile(svg)
    data = {
        "source": os.path.relpath(svg, ALTAR).replace("\\", "/"),
        "panel": [PANEL_W, PANEL_H],
        "bridge_w": BRIDGE_W,
        "polygons": [{"ext": [list(c) for c in p.exterior.coords[:-1]],
                      "holes": [[list(c) for c in r.coords[:-1]] for r in p.interiors]}
                     for p in polys],
        "bridges": [[list(c) for c in b.exterior.coords[:-1]] for b in bars],
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
