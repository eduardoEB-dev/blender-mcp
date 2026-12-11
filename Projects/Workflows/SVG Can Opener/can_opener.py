"""Turn a multi-color SVG layer set into a printable can-tab opener keychain (Bambu 3MF, one part per color).

Input : a layer set from the SVG Creation workflow (<Name>_<Color>.svg + layers.json), e.g.
        G:\\gimp-mcp\\Projects\\Spurs\\Final\\Spurs_v4
Output: G:\\Blender\\blender-mcp\\Projects\\<Name>\\  (see Project.md in this folder for the full layout)

Model (all mm, prints flat, top face up):
  body  = art silhouette (holes filled) + BORDER, BASE_T thick, in the outline color (filament 1)
          + a flat "opener block" on one side holding the can-tab slot (copied from the Coke opener)
          + a keychain tab (4 mm hole) on the opposite side
  colors = one closed shell per SVG color, standing on the body top (outline 0.8 mm, others 0.6 mm)
Each color is its own PART of one object in the 3MF, with its own filament -> no painting needed.

Run: python -I can_opener.py <layer_set_dir> [options]      (dry run first: --dry-run)
"""
import argparse, glob, json, math, os, re, shutil, subprocess, sys, uuid, zipfile
import numpy as np
import shapely
from shapely import make_valid
from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECTS = r"G:\Blender\blender-mcp\Projects"
CONVERT = os.path.join(PROJECTS, "Workflows", "3MF_Print_Optimize", "convert_printer.py")

# ---- sizes (measured from Can_Opener_-_Coca_Cola.stl, the working reference) ----
BASE_T = 4.0          # body thickness (Coke: 4 mm body + 1 mm letters)
BORDER = 1.5          # body edge outside the art silhouette
SLOT_W = 20.0         # slot width (Coke 20 mm: fits a can pull tab)
SLOT_D = 21.0         # slot depth into the body
SLOT_Z = (1.0, 3.0)   # slot floor / roof height (2 mm gap, 1 mm floor, 1 mm roof)
CHAMFER = 1.0         # 45 deg flare at the slot mouth (floor and roof)
NOTCH_W = 10.0        # finger notch cut through the floor at the slot mouth (Coke: 10 wide, round end at 10.5)
NOTCH_L = 10.5
WALL = 3.0            # solid wall each side of / behind the slot
BLOCK_W = SLOT_W + 2 * WALL       # 26 mm flat edge needed for the slot
BLOCK_D = SLOT_D + WALL           # 24 mm deep solid block behind that edge
HOLE_R = 2.0          # keychain hole radius (Coke 4 mm hole)
TAB_R = 4.0           # keychain tab outer radius (Coke r4)
HOLE_GAP = 1.0        # hole stays this far from the body edge (ring must thread)
# default size: art bbox area between Spurs example (59.7x31.1) and Coke (74x36); longest art side <= 70, shortest <= 33
AREA_DEFAULT = 2000.0
LONG_MAX = 70.0
SHORT_MAX = 33.0      # shortest art side cap (Coke body 36 / Spurs 31 tall)
SIZE_RANGE = ((59.7, 31.1), (74.0, 36.0))

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("layers", help="layer set folder (has layers.json + <Name>_<Color>.svg)")
ap.add_argument("--out-dir", help=r"output folder (default: G:\Blender\blender-mcp\Projects\<Name>)")
g = ap.add_mutually_exclusive_group()
g.add_argument("--width-mm", type=float, help="art width (default: auto size, see Project.md)")
g.add_argument("--height-mm", type=float, help="art height")
ap.add_argument("--opener", default="A", help="slot candidate letter from candidates.png (A = recommended)")
ap.add_argument("--opener-angle", type=float, help="force slot side: outward direction in degrees (270 = bottom, 0 = right, 90 = top, 180 = left)")
ap.add_argument("--lever-weight", type=float, default=1.0, help="ranking penalty, mm^2 per degree away from the nearest END of the body's long axis (slot on a short end = long lever, body clears the can). 0 = pure flatness")
ap.add_argument("--prefer-angle", type=float, help="optional extra lean toward one side (e.g. 180 = left, start of left-to-right text). Default: none")
ap.add_argument("--prefer-weight", type=float, default=0.1, help="mm^2 per degree away from --prefer-angle (only if --prefer-angle given)")
ap.add_argument("--opener-shift", type=float, default=0.0, help="slide the slot along its edge, mm (+ = counter-clockwise)")
ap.add_argument("--tab-angle", type=float, help="keychain tab direction in degrees (default: opposite the slot)")
ap.add_argument("--tab-shift", type=float, default=0.0, help="slide the tab sideways, mm")
ap.add_argument("--outline", help="outline/base color: body color, wins overlaps, fills gaps (default: Black, else White, else darkest)")
ap.add_argument("--heights", default="", help='raise per color above the body, e.g. "White=0.8,Pink=0.6" (default outline 0.8, others 0.6)')
ap.add_argument("--border", type=float, default=BORDER, help="body edge outside the art, mm")
ap.add_argument("--clean-px", type=float, default=1.5, help="cleanup opening radius, svg px (smaller keeps finer detail)")
ap.add_argument("--min-area-px", type=float, default=200, help="drop color pieces smaller than this, svg px^2")
ap.add_argument("--printer", default="X2D", help="Bambu template printer for the 3MF: X2D | A1mini | A1 | P1S | P2S")
ap.add_argument("--nozzle", default="0.4")
ap.add_argument("--blender", help="blender.exe (default: newest under Program Files\\Blender Foundation)")
ap.add_argument("--dry-run", action="store_true", help="candidates + previews + STLs only, no 3MF")
ap.add_argument("--force", action="store_true", help="overwrite an existing output 3MF / use a folder that has other files")
a = ap.parse_args()

def die(msg): sys.exit("ERROR: " + msg)

# ======================= 1. layer set -> clean color regions (svg px) =======================
meta = json.load(open(os.path.join(a.layers, "layers.json")))
NAME = meta["name"]
COLORS = [l["color"] for l in meta["layers"]]
HEX = {l["color"]: l.get("hex", "#888888") for l in meta["layers"]}
def lum(h): h = h.lstrip("#"); return sum(int(h[i:i + 2], 16) * w for i, w in zip((0, 2, 4), (0.3, 0.59, 0.11)))
OUTLINE = a.outline or next((c for c in ("Black", "White") if c in COLORS), None) or min(COLORS, key=lambda c: lum(HEX[c]))
if OUTLINE not in COLORS: die(f"--outline {OUTLINE} not in layers {COLORS}")
H = {c: (0.8 if c == OUTLINE else 0.6) for c in COLORS}
for kv in filter(None, a.heights.split(",")):
    k, v = kv.split("="); H[k.strip()] = float(v)

OUT = a.out_dir or os.path.join(PROJECTS, NAME)
BASE = f"{NAME} Can Opener"
OUT3MF = os.path.join(OUT, f"{BASE}.3mf")
if os.path.isdir(OUT) and not a.force:
    mine = {"STL", "Images", "Work", "Project.md"} | {f for f in os.listdir(OUT) if f.startswith(BASE)}
    other = [f for f in os.listdir(OUT) if f not in mine]
    if other: die(f"{OUT} already has other files {other[:5]}: pick --out-dir or --force")
if os.path.exists(OUT3MF) and not a.force and not a.dry_run: die(f"{OUT3MF} exists (--force to overwrite)")

def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def load_svg(path):  # M/C/L/Z paths (layer-set output), evenodd -> shapely   (same parser as SVG Cup Append)
    rings = []
    for d in re.findall(r'\sd="([^"]+)"', open(path).read()):
        toks = re.findall(r'[MCLQZ]|-?[\d.]+(?:e-?\d+)?', d)
        i = 0; cur = None; ring = []
        while i < len(toks):
            c = toks[i]; i += 1
            if c == "M":
                if len(ring) > 2: rings.append(np.array(ring))
                cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring = [cur]
            elif c == "C":
                while i < len(toks) and toks[i] not in "MCLQZ":
                    p = [np.array([float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])]) for k in range(3)]; i += 6
                    ring.extend(bez(cur, *p)); cur = p[2]
            elif c == "Q":                    # quadratic -> cubic (svg_to_layers output, RolledOrBowledWide 2026-12-11)
                while i < len(toks) and toks[i] not in "MCLQZ":
                    q1, q2 = (np.array([float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])]) for k in range(2)); i += 4
                    ring.extend(bez(cur, cur + 2 / 3 * (q1 - cur), q2 + 2 / 3 * (q1 - q2), q2)); cur = q2
            elif c == "L":
                while i < len(toks) and toks[i] not in "MCLQZ":
                    cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring.append(cur)
            elif c == "Z":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = []
        if len(ring) > 2: rings.append(np.array(ring))
    g = None
    for r in rings:
        p = make_valid(Polygon(r))
        g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)

def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]
def clean(g, r=None):  # drop slivers / specks (svg px)
    r = a.clean_px if r is None else min(r, a.clean_px)
    if r > 0: g = g.buffer(-r).buffer(r)
    return unary_union([p for p in polys(g) if p.area > a.min_area_px])
def filled(g): return unary_union([Polygon(p.exterior) for p in polys(g)])

L = {l["color"]: load_svg(os.path.join(a.layers, l["file"])) for l in meta["layers"]}
sil = unary_union(list(L.values())).buffer(2).buffer(-2)       # closes hairline gaps between colors
art = {}
taken = L[OUTLINE]                                               # outline wins overlaps
for c in COLORS:
    if c == OUTLINE: continue
    art[c] = clean(L[c].difference(taken)); taken = taken.union(art[c])
art[OUTLINE] = clean(sil.difference(unary_union(list(art.values()))), 0.5)   # leftovers/hairlines -> outline
art = {c: g for c, g in art.items() if not g.is_empty}
X0, Y0, X1, Y1 = sil.bounds; CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
for c in COLORS:
    if c not in art: print(f"WARNING: color {c} vanished in cleanup (try --clean-px 0.5 --min-area-px 10)")

# ======================= 2. size: svg px -> mm (y up, art centered on 0,0) =======================
wpx, hpx = X1 - X0, Y1 - Y0
if a.width_mm: s = a.width_mm / wpx
elif a.height_mm: s = a.height_mm / hpx
else:
    s = math.sqrt(AREA_DEFAULT / (wpx * hpx))
    s = min(s, LONG_MAX / max(wpx, hpx), SHORT_MAX / min(wpx, hpx))
TF = [s, 0, 0, -s, -CX * s, CY * s]
art_mm = {c: affine_transform(g, TF) for c, g in art.items()}
sil_mm = affine_transform(sil, TF)
AW, AH = wpx * s, hpx * s
print(f"art: {AW:.2f} x {AH:.2f} mm (scale {s:.5f} mm/px), outline/base color {OUTLINE}")

# body outline: filled silhouette + border, small notches closed so walls print
core = filled(sil_mm).buffer(a.border, 32).buffer(1.0, 32).buffer(-1.0, 32)
core = max(polys(core), key=lambda p: p.area)

# ======================= 3. opener slot candidates =======================
# Frame trick: rotate the body so the candidate edge's outward direction points -Y, then the slot is an
# axis-aligned 26 x 24 block standing on the lowest body point inside a 26 mm strip.
def rot_to_down(geom, ang):  # outward direction `ang` -> -Y (270 deg)
    return rotate(geom, 270 - ang, origin=(0, 0))
def rot_back(geom, ang): return rotate(geom, ang - 270, origin=(0, 0))

# Lever rule: a can opener is a lever. The slot hooks the pull tab and the user pushes the FAR end, so the slot
# must sit on a SHORT END of the body (long axis points away from it). Slot on a long side = short lever, and the
# long body sticks out sideways over the can top and hits the rim / other tab. Long axis = long side of the
# minimum rotated rectangle of the body outline.
def adiff(u, v): return abs((u - v + 180) % 360 - 180)
_mrr = list(core.minimum_rotated_rectangle.exterior.coords)[:4]
_e = max(((_mrr[i], _mrr[i + 1]) for i in range(2)), key=lambda e: math.dist(*e))
LONG_ANG = math.degrees(math.atan2(_e[1][1] - _e[0][1], _e[1][0] - _e[0][0])) % 180   # 0..180
LONG_LEN = math.dist(*_e); SHORT_LEN = min(math.dist(_mrr[0], _mrr[1]), math.dist(_mrr[1], _mrr[2]))
ASPECT = LONG_LEN / SHORT_LEN
END_ANGS = (LONG_ANG, LONG_ANG + 180)
def lever_off(ang): return min(adiff(ang, e) for e in END_ANGS) if ASPECT >= 1.15 else 0.0   # near-round: any side
print(f"long axis: {LONG_ANG:.0f}/{LONG_ANG + 180:.0f} deg, {LONG_LEN:.1f} x {SHORT_LEN:.1f} mm (aspect {ASPECT:.2f}); slot goes on a short END")

def block_at(Q, c):
    strip = Q.intersection(box(c - BLOCK_W / 2, -1e4, c + BLOCK_W / 2, 1e4))
    if strip.is_empty: return None, None
    y0 = strip.bounds[1]
    return y0, box(c - BLOCK_W / 2, y0, c + BLOCK_W / 2, y0 + BLOCK_D)

def score(ang, shift=None):
    """best slot position on side `ang`: (cost, c, y0). cost = mm^2 of material added to make the edge flat
    + material added behind (body too thin) + small pull toward the middle of that side."""
    Q = rot_to_down(core, ang); qx0, _, qx1, _ = Q.bounds
    mid = (qx0 + qx1) / 2
    if shift is not None:
        cs = [mid + shift]
    else:
        if qx1 - qx0 < BLOCK_W: cs = [mid]
        else: cs = np.arange(qx0 + BLOCK_W / 2, qx1 - BLOCK_W / 2 + 1e-6, 0.5)
    best = None
    for c in cs:
        y0, blk = block_at(Q, c)
        if blk is None: continue
        added = blk.difference(Q).area
        cost = added + 0.15 * abs(c - mid) + a.lever_weight * lever_off(ang)
        if a.prefer_angle is not None: cost += a.prefer_weight * adiff(ang, a.prefer_angle)
        if best is None or cost < best[0]: best = (cost, float(c), float(y0), added)
    return best

ANGS = np.arange(0, 360, 5.0)
sc = {float(t): score(t) for t in ANGS}
order = sorted((v[0], t) for t, v in sc.items() if v)
cands = []
for cost, t in order:   # keep sides at least 45 deg apart
    if all(min(abs(t - u), 360 - abs(t - u)) >= 45 for u, *_ in cands): cands.append((t, *sc[t]))
    if len(cands) == 3: break
LET = "ABC"
print("opener slot candidates (added = mm^2 added to flatten that side; off-axis = deg away from a long-axis end):")
for k, (t, cost, c, y0, added) in enumerate(cands):
    side = {0: "right", 90: "top", 180: "left", 270: "bottom"}.get(int(round(t / 90) * 90) % 360, "")
    kind = "END (long lever)" if lever_off(t) <= 30 else "SIDE (short lever, body hits can)"
    print(f"  {LET[k]}: angle {t:5.1f} deg (~{side}), added {added:6.1f} mm2, off-axis {lever_off(t):4.0f} deg, {kind}{'   <- recommended' if k == 0 else ''}")

if a.opener_angle is not None:
    OA = a.opener_angle % 360; best = score(OA, None)
    if a.opener_shift: best = score(OA, best[1] - (rot_to_down(core, OA).bounds[0] + rot_to_down(core, OA).bounds[2]) / 2 + a.opener_shift)
    src = f"--opener-angle {OA}"
else:
    k = LET.index(a.opener.upper()); OA = cands[k][0]; best = sc[OA]
    if a.opener_shift:
        Q = rot_to_down(core, OA); best = score(OA, best[1] - (Q.bounds[0] + Q.bounds[2]) / 2 + a.opener_shift)
    src = f"candidate {a.opener.upper()}"
_, SC, SY0, ADDED = best
print(f"slot: {src}, angle {OA:.1f} deg, edge flattened with {ADDED:.1f} mm2 added")
if ADDED > 120: print("WARNING: a lot of material added to flatten that side; check candidates.png / ASK the user")
if lever_off(OA) > 30: print(f"WARNING: slot is {lever_off(OA):.0f} deg off the long axis (on a long SIDE): short lever, body will hit the can. ASK the user")

# body in the rotated frame: core + block (concave corners rounded), then rotate back
Q = rot_to_down(core, OA)
_, blk = block_at(Q, SC)
bodyQ = unary_union([Q, blk]).buffer(2.0, 32).buffer(-2.0, 32)
# keep the slot edge dead flat (the closing above can bulge it): clip below the edge line
bodyQ = bodyQ.difference(box(SC - BLOCK_W / 2, -1e4, SC + BLOCK_W / 2, SY0))   # only under the block
body = rot_back(bodyQ, OA)

# ======================= 4. keychain tab =======================
TA = (OA + 180) % 360 if a.tab_angle is None else a.tab_angle % 360
# tab frame: tab direction -> +Y. Slot axis passes through (SC) in slot frame; use same line when opposite.
P = rotate(body, 90 - TA, origin=(0, 0))
if a.tab_angle is None:
    # x of the slot center line in the tab frame
    sc_pt = rotate(rot_back(Point(SC, SY0), OA), 90 - TA, origin=(0, 0)); tx = sc_pt.x + a.tab_shift
else:
    tx = (P.bounds[0] + P.bounds[2]) / 2 + a.tab_shift
strip = P.intersection(box(tx - TAB_R, -1e4, tx + TAB_R, 1e4))
if strip.is_empty: die("tab line misses the body: use --tab-shift / --tab-angle")
hy = strip.bounds[3] + HOLE_R + HOLE_GAP
while not P.intersection(Point(tx, hy).buffer(HOLE_R + HOLE_GAP, 64)).is_empty: hy += 0.25
tab = unary_union([Point(tx, hy).buffer(TAB_R, 64), box(tx - TAB_R, hy - TAB_R - 6, tx + TAB_R, hy)])
tab = tab.intersection(box(-1e4, strip.bounds[1] + 2, 1e4, 1e4))
P = unary_union([P, tab]).buffer(1.0, 32).buffer(-1.0, 32)
P = P.difference(Point(tx, hy).buffer(HOLE_R, 64))
body = rotate(P, TA - 90, origin=(0, 0))
hole_c = rotate(Point(tx, hy), TA - 90, origin=(0, 0))
body = max(polys(body), key=lambda p: p.area)   # one piece
if len(body.interiors) != 1: print(f"WARNING: body has {len(body.interiors)} holes (expected 1 = keychain hole)")

# move everything so the body's min corner is at (0, 0)
bx0, by0, bx1, by1 = body.bounds
def sh(g): return translate(g, -bx0, -by0)
body = sh(body); art_mm = {c: sh(g) for c, g in art_mm.items()}; hole_c = sh(hole_c)
BW, BH = bx1 - bx0, by1 - by0
print(f"body: {BW:.2f} x {BH:.2f} mm, {BASE_T} mm thick (+ up to {max(H.values())} mm art) -> "
      f"reference range {SIZE_RANGE[0][0]}x{SIZE_RANGE[0][1]} .. {SIZE_RANGE[1][0]}x{SIZE_RANGE[1][1]}")
print(f"keychain hole: d {2 * HOLE_R} mm at ({hole_c.x:.2f}, {hole_c.y:.2f}), tab angle {TA:.1f} deg")
# art must not cover the hole
for c, g in art_mm.items():
    if g.distance(hole_c) < HOLE_R + 0.5: die(f"art color {c} reaches the keychain hole")

# slot transform for Blender: slot frame (x across slot, y into body, z up) -> world
# world = rot_back(p) - (bx0, by0); rot_back = rotate by (OA - 270) deg
phi = math.radians(OA - 270)
SLOT = {"cx": SC, "y0": SY0, "phi": phi, "dx": -bx0, "dy": -by0}

# ======================= 5. candidates image =======================
from PIL import Image, ImageDraw, ImageFont
os.makedirs(OUT, exist_ok=True)
for d in ("STL", "Images", "Work"): os.makedirs(os.path.join(OUT, d), exist_ok=True)

def draw_geom(dr, g, fill, tf, outline=None):
    for p in polys(g):
        dr.polygon([tf(x, y) for x, y in p.exterior.coords], fill=fill, outline=outline)
def raster(g, tf, size):
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for p in polys(g):
        d.polygon([tf(x, y) for x, y in p.exterior.coords], fill=255)
        for r in p.interiors: d.polygon([tf(x, y) for x, y in r.coords], fill=0)
    return m

def candidates_png(path):
    # raw core + candidate blocks, in mm (core frame, before shifting)
    pad = 60; S = 10.0
    allg = [core] + [rot_back(block_at(rot_to_down(core, t), c)[1], t) for t, _, c, _, _ in cands]
    gx0, gy0, gx1, gy1 = unary_union(allg).bounds
    size = (int((gx1 - gx0) * S + 2 * pad), int((gy1 - gy0) * S + 2 * pad))
    tf = lambda x, y: (pad + (x - gx0) * S, size[1] - pad - (y - gy0) * S)
    im = Image.new("RGB", size, (245, 245, 245)); dr = ImageDraw.Draw(im)
    draw_geom(dr, core, (200, 200, 200), tf)
    for c in [OUTLINE] + [c for c in art_mm if c != OUTLINE]:
        g = affine_transform(art[c], TF)
        im.paste(HEX[c], (0, 0), raster(g, tf, size))
    try: font = ImageFont.truetype("arialbd.ttf", 34)
    except OSError: font = ImageFont.load_default()
    cols = [(220, 30, 30), (30, 90, 220), (20, 150, 60)]
    for k, (t, _, c, y0, _) in enumerate(cands):
        b = rot_back(block_at(rot_to_down(core, t), c)[1], t)
        dr.line([tf(x, y) for x, y in b.exterior.coords], fill=cols[k], width=5)
        mouth = rot_back(Point(c, y0 - 6), t)
        dr.text(tf(mouth.x, mouth.y), LET[k], fill=cols[k], font=font, anchor="mm")
    dr.text((10, 10), "slot candidates: A = flattest (recommended). Box = 26x24 mm slot block.", fill=(0, 0, 0))
    im.save(path)
candidates_png(os.path.join(OUT, "Images", "candidates.png"))
print(f"candidates image: {os.path.join(OUT, 'Images', 'candidates.png')}")

# ======================= 6. Blender: extrude, cut slot, STLs, previews, .blend =======================
def tris(g, seg=1.0):
    g = shapely.segmentize(g.simplify(0.01), seg)
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]

FIL = [OUTLINE] + [c for c in COLORS if c != OUTLINE and c in art_mm]       # filament order: 1 = body/outline
job = {"name": NAME, "base": BASE, "out": OUT, "base_t": BASE_T, "hex": HEX, "filaments": FIL,
       "body": tris(body, 2.0), "colors": {c: {"tris": tris(art_mm[c]), "h": H[c]} for c in FIL},
       "slot": dict(SLOT, w=SLOT_W, d=SLOT_D, z0=SLOT_Z[0], z1=SLOT_Z[1], ch=CHAMFER, nw=NOTCH_W, nl=NOTCH_L),
       "save_blend": not a.dry_run}
jp = os.path.join(OUT, "Work", f"{NAME}_job.json"); json.dump(job, open(jp, "w"))

blender = a.blender or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
if not blender: die("blender.exe not found (--blender)")
r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                    "--python", os.path.join(HERE, "opener_blender.py"), "--", jp], capture_output=True, text=True)
for ln in r.stdout.splitlines():
    if ln.startswith(("  ", "@@")) or "Error" in ln: print(ln)
if r.returncode: die("blender failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
mesh = json.load(open(os.path.join(OUT, "Work", f"{NAME}_mesh.json")))
bad = [p["name"] for p in mesh["parts"] if p["nonmanifold"]]
if bad: die(f"non-manifold parts after Blender: {bad}")

if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (candidates.png, preview_*.png). No 3MF written.")
    sys.exit(0)

# ======================= 7. 3MF: one object, one part per color =======================
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
parts = mesh["parts"]; OID = len(parts) + 1; U = lambda: str(uuid.uuid4())
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
       f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
for i, p in enumerate(parts, 1):
    sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
    sub.append("".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in p["vertices"]))
    sub.append("    </vertices>\n    <triangles>\n")
    sub.append("".join(f'     <triangle v1="{u}" v2="{v}" v3="{w}"/>\n' for u, v, w in p["triangles"]))
    sub.append("    </triangles>\n   </mesh>\n  </object>\n")
sub.append(" </resources>\n</model>\n")
comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                for i in range(1, len(parts) + 1))
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{BASE}</metadata>\n <resources>\n  <object id="{OID}" p:UUID="{U()}" type="model">\n   <components>\n{comps}'
        f'   </components>\n  </object>\n </resources>\n <build p:UUID="{U()}">\n'
        f'  <item objectid="{OID}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {128 - BW / 2:.4f} {128 - BH / 2:.4f} 0" printable="1"/>\n'
        f' </build>\n</model>\n')
nf = len(FIL)
pxml = "".join(
    f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{p["name"]}"/>\n'
    f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
    f'      <metadata key="extruder" value="{FIL.index(p["color"]) + 1}"/>\n'
    f'      <mesh_stat face_count="{len(p["triangles"])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
    for i, p in enumerate(parts, 1))
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <object id="{OID}">\n    <metadata key="name" value="{BASE}"/>\n'
      f'    <metadata key="extruder" value="1"/>\n    <metadata face_count="{sum(len(p["triangles"]) for p in parts)}"/>\n{pxml}  </object>\n'
      f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{NAME}"/>\n'
      f'    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
      f'    <model_instance>\n      <metadata key="object_id" value="{OID}"/>\n      <metadata key="instance_id" value="0"/>\n'
      f'      <metadata key="identify_id" value="100"/>\n    </model_instance>\n  </plate>\n</config>\n')
seed_cfg = {"printer_settings_id": "seed", "nozzle_diameter": [a.nozzle], "printable_area": ["0x0", "256x0", "256x256", "0x256"],
            "filament_colour": [HEX[c].upper() for c in FIL], "filament_settings_id": ["Bambu PLA Basic"] * nf,
            "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
files = {
    "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
    "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/_rels/3dmodel.model.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
    "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(seed_cfg, indent=4),
}
seed = os.path.join(OUT, "Work", f"{BASE}_seed.3mf")
with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in files.items(): z.writestr(k, v)
staged = os.path.join(OUT, "Work", f"{BASE}_staged.3mf")
if os.path.exists(staged): os.remove(staged)
r = subprocess.run([sys.executable, "-I", CONVERT, seed, staged, "--printer", a.printer, "--nozzle", a.nozzle], capture_output=True, text=True)
print("\n".join("  " + l for l in r.stdout.splitlines() if l.startswith(("filament", "target", "WARN", "FAIL", "plate"))))
if r.returncode or not os.path.exists(staged): die("convert_printer failed:\n" + r.stdout[-2000:] + r.stderr[-2000:])
sys.stdout.flush()
v = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_3mf.py"), staged])
if v.returncode: die("staged 3MF did not pass validation; destination untouched. Read the defect counts above.")
os.replace(staged, OUT3MF)
print("filaments: " + ", ".join(f"{i + 1}={c} {HEX[c]}" for i, c in enumerate(FIL)))
print(f"wrote {OUT3MF}")
sys.path.insert(0, os.path.dirname(CONVERT)); from tmf_common import thin_report   # thin lines vs nozzle (2026-12-11)
for lv, m in thin_report(OUT3MF, "thicken those lines in the art SVG"):
    if lv == "WARN": print(m)

# ======================= 8. Project.md (repo rule: every project folder has one) =======================
pm = os.path.join(OUT, "Project.md")
if not os.path.exists(pm):
    open(pm, "w", encoding="utf-8").write(
        f"# {NAME}\n\n## Context\n- Blend: `Projects/{os.path.basename(OUT)}/{BASE}.blend`\n"
        f"- Current part: can opener built by Workflows/SVG Can Opener -> `{BASE}.3mf`\n- Next: user test print\n\n"
        f"## Notes\n- Layer set: `{os.path.abspath(a.layers)}`\n"
        f"- Art {AW:.2f}x{AH:.2f} mm, body {BW:.2f}x{BH:.2f}x{BASE_T} mm, slot angle {OA:.0f} deg, tab angle {TA:.0f} deg\n"
        f"- Filaments: {', '.join(f'{i + 1}={c}' for i, c in enumerate(FIL))}\n")
    print(f"wrote {pm}")
