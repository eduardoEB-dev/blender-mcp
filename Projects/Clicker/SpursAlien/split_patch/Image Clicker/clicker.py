"""Flat CLICKER from a multi-color SVG set (one command: layout -> Blender -> 3MFs per printer).

Input : folder of <Name>_<Color>.svg (layers.json optional), e.g. G:\\gimp-mcp\\Projects\\SVG\\<Name>\\Final\\<Name>
Output: G:\\Blender\\blender-mcp\\Projects\\Clicker\\<Name>\\vN\\   (see Project.md in this folder)

Face  = the art (default 45 mm wide), keycap socket in its back. --face down: colors inlaid 0.6 mm and printed on the
        bed (smooth, no supports). --face up: colors raised on top (ironed), socket opens on the bed.
Body  = cup that follows the face outline (+ gap + wall), MX switch hole in its floor, keyring loop, 'TryCatch Designs'
        debossed on the bottom. Prints floor down, no supports.
3MF   = plate 1 Face (multi-color), plate 2 Body (one color). Real holes only, no negative parts.

Run: python -I clicker.py <svg_dir> --face down|up --out-dir <...\\Clicker\\<Name>\\vN> --name <Name> [--dry-run] [options]
"""
import argparse, glob, json, os, re, sys
import numpy as np
from shapely import make_valid
from shapely.ops import polylabel
from shapely.affinity import affine_transform
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clicker_lib as C

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("svgs", help="folder with <Name>_<Color>.svg (layers.json optional)")
ap.add_argument("--face", required=True, choices=["down", "up"], help="face print side (ASK the user): down = colors on the bed, up = raised colors")
ap.add_argument("--name", help="output name (default: layers.json name or the SVG prefix)")
ap.add_argument("--out-dir", help=r"G:\Blender\blender-mcp\Projects\Clicker\<Name>\vN")
ap.add_argument("--switch", default="mx", help="mx (default) | choc (low profile, untested)")
ap.add_argument("--width-mm", type=float, help="art width, mm (default 45)")
ap.add_argument("--height-mm", type=float, help="art height, mm (instead of width)")
ap.add_argument("--keep-main", type=float, default=0, help="svg px: keep only the biggest piece (drops loose bits). 0 = off")
ap.add_argument("--outline", help="base color: face plate color (default Black, else White, else darkest)")
ap.add_argument("--body-color", help="body (cup) filament, one of the SVG colors (default: the base color)")
ap.add_argument("--merge", help='fold one color into another, e.g. "Blue=Navy"')
ap.add_argument("--stack", default="auto", choices=["auto", "top", "outline"], help="who wins overlaps (auto = top if layers.json)")
ap.add_argument("--fill-holes", help="color for gaps enclosed by the art (default: base color)")
ap.add_argument("--close", type=float, default=1.0, help="mm: fill notches in the face outline")
ap.add_argument("--clean-px", type=float, default=1.5); ap.add_argument("--min-area-px", type=float, default=200)
ap.add_argument("--heights", default="", help='face up only: relief per color, e.g. "Black=1.5" (default 1.0)')
ap.add_argument("--thicken", default="", help='widen a color\'s THIN lines (< 0.42 mm) only, e.g. "Brown=0.3"')
ap.add_argument("--thicken-gap", type=float, default=0.5)
ap.add_argument("--tab-angle", type=float, default=90.0, help="loop direction, deg (90 = top)")
ap.add_argument("--tab-shift", type=float, default=0.0, help="slide the loop sideways, mm")
ap.add_argument("--no-logo", action="store_true", help="no engraving (default now; kept for old commands)")
ap.add_argument("--logo", action="store_true", help="engrave 'TryCatch Designs' under the body: ONLY when the user says the design goes FREE on MakerWorld (default off: sold designs)")
ap.add_argument("--printers", default="X2D,A1mini", help="X2D,A1mini,A1,P1S,P2S (A1mini skipped if > 4 filaments)")
ap.add_argument("--nozzle02", default="no", choices=["no", "yes"], help="also write 0.2 nozzle copies (thin lines; user prefers thicken)")
ap.add_argument("--blender"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
die = C.die
SW, FIT = C.load_switch(a.switch)
def lum(h): h = h.lstrip("#"); return sum(int(h[i:i + 2], 16) * w for i, w in zip((0, 2, 4), (0.3, 0.59, 0.11)))

# ======================= 1. SVG set -> color regions (svg px)  (same parser as the keychain / holder) =======================
lj = os.path.join(a.svgs, "layers.json")
if os.path.exists(lj):
    meta = json.load(open(lj)); NAME0 = meta["name"]
    LAY = [(l["color"], os.path.join(a.svgs, l["file"]), l.get("hex")) for l in meta["layers"]]
else:
    fs = [f for f in sorted(glob.glob(os.path.join(a.svgs, "*.svg")))
          if not re.search(r"preview|allcolors|_check", os.path.basename(f), re.I) and "_" in os.path.basename(f)]
    if not fs: die(f"no <Name>_<Color>.svg files in {a.svgs}")
    NAME0 = os.path.basename(fs[0]).rsplit("_", 1)[0]
    LAY = [(os.path.basename(f)[:-4].rsplit("_", 1)[1], f, None) for f in fs]
LAY = [(c, f, h or (re.search(r'fill="(#[0-9A-Fa-f]{6})"', open(f).read()) or [None, "#888888"])[1]) for c, f, h in LAY]
NAME = a.name or NAME0
COLORS = [c for c, _, _ in LAY]; HEX = {c: h.upper() for c, _, h in LAY}
OUTLINE = a.outline or next((c for c in ("Black", "White") if c in COLORS), None) or min(COLORS, key=lambda c: lum(HEX[c]))
if OUTLINE not in COLORS: die(f"--outline {OUTLINE} not in colors {COLORS}")
BODYC = a.body_color or OUTLINE
if BODYC not in COLORS: die(f"--body-color {BODYC} not in colors {COLORS}")
RELIEF = {c: FIT["relief"] for c in COLORS}
for kv in filter(None, a.heights.split(",")):
    k, v = kv.split("="); RELIEF[k.strip()] = float(v)
print(f"set: {NAME}, colors {', '.join(f'{c} {HEX[c]}' for c in COLORS)}, base {OUTLINE}, body {BODYC}, face {a.face}")
OUT = a.out_dir or os.path.join(C.ROOT, NAME)
BASE = f"{NAME} Clicker"
C.guard_out(OUT, BASE, a.dry_run, a.force)


def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def load_svg(path):
    rings = []
    for d in re.findall(r'\sd="([^"]+)"', open(path).read()):
        toks = re.findall(r'[MCLZ]|-?[\d.]+(?:e-?\d+)?', d)
        i = 0; cur = None; ring = []
        while i < len(toks):
            c = toks[i]; i += 1
            if c == "M":
                if len(ring) > 2: rings.append(np.array(ring))
                cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring = [cur]
            elif c == "C":
                while i < len(toks) and toks[i] not in "MCLZ":
                    p = [np.array([float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])]) for k in range(3)]; i += 6
                    ring.extend(bez(cur, *p)); cur = p[2]
            elif c == "L":
                while i < len(toks) and toks[i] not in "MCLZ":
                    cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring.append(cur)
            elif c == "Z":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = []
        if len(ring) > 2: rings.append(np.array(ring))
    g = None
    for r in rings:
        p = make_valid(Polygon(r)); g = p if g is None else g.symmetric_difference(p)
    if g is None: die(f"no paths in {path}")
    return g.buffer(0)


polys = C.polys
def clean(g, r=None):
    r = a.clean_px if r is None else min(r, a.clean_px)
    if r > 0: g = g.buffer(-r).buffer(r)
    return unary_union([p for p in polys(g) if p.area > a.min_area_px])
filled = C.filled

L = {c: load_svg(f) for c, f, _ in LAY}
for kv in filter(None, (a.merge or "").split(",")):
    src, dst = [t.strip() for t in kv.split("=")]
    if src not in L or dst not in L: die(f"--merge {kv}: colors are {list(L)}")
    L[dst] = L[dst].union(L.pop(src)); COLORS.remove(src); print(f"merge: {src} -> {dst}")
sil = unary_union(list(L.values())).buffer(2).buffer(-2)
if a.keep_main > 0:
    pieces = sorted(polys(sil.buffer(-a.keep_main)), key=lambda p: -p.area)
    if not pieces: die("--keep-main too big: nothing left")
    mask = pieces[0].buffer(a.keep_main + 2)
    print(f"keep-main {a.keep_main:g}px: kept the biggest of {len(pieces)} pieces, dropped {len(pieces) - 1}")
    L = {c: g.intersection(mask) for c, g in L.items()}
    sil = sil.intersection(mask)
sil = max(polys(sil), key=lambda p: p.area) if len(polys(sil)) > 1 and a.keep_main > 0 else sil
STACK = a.stack if a.stack != "auto" else ("top" if os.path.exists(lj) else "outline")
art = {}
if STACK == "top":
    taken = None
    for c in reversed(COLORS):
        art[c] = clean(L[c] if taken is None else L[c].difference(taken)); taken = L[c] if taken is None else taken.union(L[c])
    art.pop(OUTLINE)
else:
    taken = L[OUTLINE]
    for c in COLORS:
        if c == OUTLINE: continue
        art[c] = clean(L[c].difference(taken)); taken = taken.union(art[c])
gaps = filled(sil).difference(sil)
if a.fill_holes and a.fill_holes != OUTLINE:
    if a.fill_holes not in art: die(f"--fill-holes {a.fill_holes} not in {COLORS}")
    art[a.fill_holes] = clean(art[a.fill_holes].union(gaps), 0.5)
art = {c: g for c, g in art.items() if not g.is_empty}
X0, Y0, X1, Y1 = sil.bounds; CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
wpx, hpx = X1 - X0, Y1 - Y0

# ======================= 2. size (default 45 mm wide) =======================
if a.height_mm: SCALE, how = a.height_mm / hpx, "--height-mm"
else: SCALE, how = (a.width_mm or 45.0) / wpx, ("--width-mm" if a.width_mm else "default 45 mm wide")
TF = [SCALE, 0, 0, -SCALE, -CX * SCALE, CY * SCALE]
print(f"art: {wpx * SCALE:.2f} x {hpx * SCALE:.2f} mm ({how})")
core = filled(affine_transform(sil, TF))
if a.close > 0: core = core.buffer(a.close, 32).buffer(-a.close, 32)
core = Polygon(C.biggest(core).exterior)
art_mm = {c: affine_transform(g, TF).intersection(core) for c, g in art.items()}
TH = [[t.strip() for t in kv.split("=")] for kv in filter(None, a.thicken.split(","))]
for c, d in TH:
    if c != OUTLINE and c not in art_mm: die(f"--thicken {c}={d}: colors are {[OUTLINE] + list(art_mm)}")
for c, d in [x for x in TH if x[0] != OUTLINE]:          # same rule as the keychain (RolledOrBowled v3)
    d = float(d)
    g = art_mm[c]; others = unary_union([art_mm[o] for o in art_mm if o != c] or [Polygon()])
    base_g = core.difference(unary_union(list(art_mm.values())))
    keepgap = base_g.difference(base_g.buffer(-a.thicken_gap / 2, 16).buffer(a.thicken_gap / 2, 16)).buffer(0)
    grown = g
    for _ in range(3):
        thin = grown.difference(grown.buffer(-C.LINE04 / 2, 16).buffer(C.LINE04 / 2, 16))
        if thin.area < 0.02 * grown.area: break
        grown = grown.union(thin.buffer(d / 2, 16)).intersection(core).difference(others).difference(keepgap).buffer(0)
    print(f"thicken: {c} thin lines +{d:g} mm ({g.area:.1f} -> {grown.area:.1f} mm2)")
    art_mm[c] = grown
art_mm[OUTLINE] = core.difference(unary_union([g for c, g in art_mm.items() if c != OUTLINE] or [Polygon()])).buffer(0)
for c, d in [x for x in TH if x[0] == OUTLINE]:    # base-color keylines (inlaid/raised too): widen them into the colors next to them
    d = float(d); g = art_mm[OUTLINE]; grown = g
    for _ in range(3):
        thin = grown.difference(grown.buffer(-C.LINE04 / 2, 16).buffer(C.LINE04 / 2, 16))
        if thin.area < 0.02 * grown.area: break
        grown = grown.union(thin.buffer(d / 2, 16)).intersection(core).buffer(0)
    for o in [k for k in art_mm if k != OUTLINE]: art_mm[o] = art_mm[o].difference(grown).buffer(0)
    print(f"thicken: {c} (base) thin lines +{d:g} mm ({g.area:.1f} -> {grown.area:.1f} mm2)")
    art_mm[OUTLINE] = grown
for c in COLORS:
    if c not in art_mm or art_mm[c].area < 0.5: print(f"WARNING: color {c} vanished (try --clean-px 0.5 --min-area-px 10)")
def tidy(g):   # split pieces that touch at a point + drop slivers (bow-ties = non-manifold slabs)
    g = g.buffer(-0.02, 8).buffer(0.02, 8)
    return unary_union([p for p in polys(g) if p.area > 0.05]) if not g.is_empty else g
art_mm = {c: tidy(g) for c, g in art_mm.items()}
art_mm = {c: g for c, g in art_mm.items() if g.area >= 0.5}

# ======================= 3. switch spot, heights, body =======================
FACE_T = FIT["face_cover"] + SW["socket_depth"]
TOTAL_T = FACE_T + (max(RELIEF[c] for c in art_mm) if a.face == "up" else 0.0)
cen, how = C.socket_center(core, SW, FIT)
if cen is None: die(how)
Z = C.stack(SW, FIT, TOTAL_T)
C.print_stack(Z, SW, FIT, TOTAL_T)
BD = C.body2d(core, cen, SW, FIT, a.tab_angle, a.tab_shift)
pocket_f, stem_f = C.socket2d(SW, cen)
hb = SW["hole"] / 2; pb = SW["clip_y"] / 2
from shapely.geometry import box
hole_b = box(cen[0] - hb, cen[1] - hb, cen[0] + hb, cen[1] + hb); pocket_b = box(cen[0] - pb, cen[1] - pb, cen[0] + pb, cen[1] + pb)
fx0, fy0, fx1, fy1 = core.bounds
bx0, by0, bx1, by1 = unary_union([BD["outer"], BD["ring"]]).bounds
print(f"face: {fx1 - fx0:.2f} x {fy1 - fy0:.2f} x {TOTAL_T:.1f} mm ({'colors inlaid 0.6, printed face down' if a.face == 'down' else 'colors raised, printed face up'})")
print(f"switch: center ({cen[0] - fx0:.1f}, {cen[1] - fy0:.1f}) mm from the face's lower-left ({how})")
print(f"body: {bx1 - bx0:.2f} x {by1 - by0:.2f} x {Z['rim']:.1f} mm (cup gap {FIT['gap']:g}, wall {FIT['wall']:g}), loop d{FIT['loop_id']:g} hole")
lr = BD["logo_region"]
lc = lr.centroid if lr.contains(lr.centroid) else polylabel(C.biggest(lr), 0.1)
LOGO = None if a.no_logo or not a.logo or lr.is_empty else {"text": C.LOGO_TEXT, "region": C.coords(lr), "center": [lc.x, lc.y],
                                              "depth": FIT["logo_depth"], "min_cap": FIT["logo_min_cap"]}

# ======================= 4. thin lines (0.4 nozzle) =======================
THIN = {c: C.thin_pct(g) for c, g in art_mm.items()}
print("thin lines (% of area under a 0.42 mm line): " + ", ".join(f"{c} {v:.1f}%" for c, v in THIN.items()))
worst = max(THIN, key=THIN.get)
if THIN[worst] > 5:
    tw = ", ".join(f"{c} {v:.0f}%" for c, v in THIN.items() if v > 5)
    print(f"THIN LINES: {tw} narrower than a 0.4 nozzle line -> ASK the user: thicken (--thicken {worst}=0.3, check layout.png) "
          f"or a 0.2 nozzle copy (--nozzle02 yes). User prefers 0.4.")

# ======================= 5. layout image =======================
layers = [(HEX[c], art_mm[c]) for c in [OUTLINE] + [c for c in COLORS if c != OUTLINE] if c in art_mm]
C.layout_png(os.path.join(OUT, "Images", "layout.png"), BD["outer"], BD["cavity"], BD["ring"], layers, cen, SW,
             f"face {fx1 - fx0:.1f} x {fy1 - fy0:.1f}, body grey (cavity white), blue = switch hole, magenta = thinner than 0.42 mm",
             magenta=unary_union([C.thin_area(g) for g in art_mm.values()]))
print(f"layout image: {os.path.join(OUT, 'Images', 'layout.png')}")

# ======================= 6. Blender =======================
FIL = [OUTLINE] + [c for c in COLORS if c != OUTLINE and c in art_mm]
if BODYC not in FIL: FIL.append(BODYC)
T = C.tris
job = {"name": NAME, "base": BASE, "out": OUT, "hex": HEX, "filaments": FIL, "outline": OUTLINE, "body_color": BODYC,
       "face_dir": a.face, "face_t": FACE_T, "inlay": FIT["inlay"], "z": Z, "sw": SW, "fit": FIT, "center": list(cen),
       "core": T(core, 2.0), "colors": {c: {"tris": T(art_mm[c]), "h": RELIEF[c]} for c in FIL if c in art_mm},
       "outer": T(BD["outer"], 2.0, 0.04), "ring": T(BD["ring"]), "cavity": T(BD["cavity"], 2.0, 0.04),
       "pocket_b": T(pocket_b), "hole_b": T(hole_b), "pocket_f": T(pocket_f, 0.5), "stem_f": T(stem_f, 0.3),
       "wall_pt": list(BD["wall_pt"]), "loop_c": list(BD["loop_c"]), "logo": LOGO, "save_blend": not a.dry_run}
jp = os.path.join(OUT, "Work", f"{NAME}_job.json"); json.dump(job, open(jp, "w"))
out = C.run_blender("clicker_blender.py", jp, a.blender)
mesh = json.load(open(os.path.join(OUT, "Work", f"{NAME}_mesh.json")))
if any(ln.startswith("@@ probe") and ln.endswith("FAIL") for ln in out.splitlines()): die("a probe FAILED (see above)")
if any(re.search(r"nonmanifold [1-9]|degenerate [1-9]", ln) for ln in out.splitlines()): die("non-manifold / degenerate part (see @@ part lines)")
if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (layout, preview_front/angle/section/bottom/print). No 3MF written.")
    sys.exit(0)

# ======================= 7. 3MF: plate 1 Face, plate 2 Body; printers =======================
parts = mesh["parts"]
groups = [("Face", [i for i, p in enumerate(parts, 1) if p["object"] == "Face"], "Face"),
          ("Body", [i for i, p in enumerate(parts, 1) if p["object"] == "Body"], "Body")]
seed = os.path.join(OUT, "Work", f"{BASE}_seed.3mf")
C.write_seed(seed, NAME, BASE, parts, groups, FIL, HEX)
sets = {f"{BASE} - Face": dict(C.NOSUP, **(C.IRON if a.face == "up" else {})), f"{BASE} - Body": dict(C.NOSUP)}
outs = C.optimize(seed, OUT, BASE, a.printers, ["0.4"] + (["0.2"] if a.nozzle02 == "yes" else []), sets, len(FIL), a.force)
print("filaments: " + ", ".join(f"{i + 1}={c} {HEX[c]}" for i, c in enumerate(FIL)))
json.dump({"name": NAME, "mode": "flat", "svgs": os.path.abspath(a.svgs), "face": a.face, "switch": a.switch,
           "face_mm": [fx1 - fx0, fy1 - fy0, TOTAL_T], "body_mm": [bx1 - bx0, by1 - by0, Z["rim"]], "z": Z,
           "filaments": FIL, "hex": {c: HEX[c] for c in FIL}, "body_color": BODYC, "thin_pct": THIN, "logo": LOGO is not None, "outputs": outs,
           "assign": dict([("Face", FIL.index(OUTLINE) + 1), (f"{OUTLINE} art", FIL.index(OUTLINE) + 1), ("Body", FIL.index(BODYC) + 1)]
                          + [(c, FIL.index(c) + 1) for c in FIL if c != OUTLINE and c in art_mm]),
           "args": sys.argv[1:]}, open(os.path.join(OUT, "Work", "build.json"), "w"), indent=1)
