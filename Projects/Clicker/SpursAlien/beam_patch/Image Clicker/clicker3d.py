"""3D CLICKER from a 3D model (GLB/GLTF/.blend with colors, or STL/OBJ one color). One command per stage.

Input : model file (Tripo/other GLB), e.g. G:\\Blender\\blender-mcp\\Projects\\NPMixUp\\TripoExports\\GIrl\\GirlElf.glb
Output: G:\\Blender\\blender-mcp\\Projects\\Clicker\\<Name>\\vN\\   (see Project.md in this folder)

Cap  = the model (default 45 mm across), colors from the GLB painted per triangle (k colors, --colors), keycap socket
       in its flat back. --base cut: model cut flat where it is wide enough for the socket (chunky models);
       --base plinth: model stands on a flat plinth that holds the socket (figures on thin feet). auto picks.
       Prints back down (socket opens on the bed). The model itself may need supports (overhang report).
Body = cup that follows the cap's lowest 5.6 mm (+ gap + wall), MX switch hole, keyring loop, 'TryCatch Designs' bottom.
       --body beam: round flared "light beam" stand instead (narrow top, flat wide bottom, no loop); the cap gets a
       round post (body color) under its center that slides into the beam top; model cut flat just above the post.
3MF  = plate 1 Cap (painted), plate 2 Body (one color).

Stages: --prep (orient views only) -> --dry-run -> build.
Run: python -I clicker3d.py <model> --out-dir <...\\Clicker\\<Name>\\vN> --name <Name> [--prep | --dry-run] [options]
"""
import argparse, json, os, sys
import numpy as np
from shapely.geometry import MultiLineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clicker_lib as C

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("model"); ap.add_argument("--name", required=True); ap.add_argument("--out-dir")
ap.add_argument("--rot", default="0,0,0", help='degrees "x,y,z" applied after import (Blender: Z up, front = -Y)')
ap.add_argument("--size-mm", type=float, default=45.0, help="widest side across X/Y, mm (default 45)")
ap.add_argument("--height-mm", type=float, help="model height instead of --size-mm")
ap.add_argument("--max-tris", type=int, default=250000, help="decimate bigger models to this many triangles")
ap.add_argument("--colors", type=int, default=4, help="filaments for the cap (GLB colors grouped to this many; A1 mini max 4)")
ap.add_argument("--base", default="auto", choices=["auto", "cut", "plinth"], help="cut flat / stand on a plinth / auto")
ap.add_argument("--cut-mm", type=float, help="cut height above the model bottom (base cut), default: lowest that fits the socket")
ap.add_argument("--switch", default="mx"); ap.add_argument("--body-color", help="body filament: a cap color name (default the main color)")
ap.add_argument("--tab-angle", type=float, default=90.0); ap.add_argument("--tab-shift", type=float, default=0.0)
ap.add_argument("--no-logo", action="store_true")
ap.add_argument("--body", default="cup", choices=["cup", "beam"], help="cup (follows the base + keyring loop) or beam (flared round stand)")
ap.add_argument("--beam-bottom-mm", type=float, default=40.0, help="beam: bottom diameter (default 40)")
ap.add_argument("--beam-curve", type=float, default=2.2, help="beam: flare shape, 1 = straight cone, higher = more bell (default 2.2)")
ap.add_argument("--beam-post-mm", type=float, default=1.0, help="beam: post this much taller than the socket needs = clearance under the model when pressed")
ap.add_argument("--supports", default="auto", choices=["auto", "on", "off"], help="cap supports (auto: on when overhang > 40 mm2)")
ap.add_argument("--printers", default="X2D,A1mini")
ap.add_argument("--voxel", type=float, default=0.2, help="voxel size if the model has holes (open edges)")
ap.add_argument("--prep", action="store_true", help="import + orient views only")
ap.add_argument("--blender"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
die = C.die
SW, FIT = C.load_switch(a.switch)
NAME = a.name; BASE = f"{NAME} Clicker"
OUT = a.out_dir or os.path.join(C.ROOT, NAME)
if not os.path.isfile(a.model): die(f"no file {a.model}")
C.guard_out(OUT, BASE, a.dry_run or a.prep, a.force)
WORK = os.path.join(OUT, "Work")

# ======================= 1. import / orient / colors (Blender) =======================
rot = [float(x) for x in a.rot.split(",")]
jp = os.path.join(WORK, f"{NAME}_prep.json")
json.dump({"mode": "prep", "src": os.path.abspath(a.model), "out": OUT, "rot": rot, "size_mm": None if a.height_mm else a.size_mm,
           "height_mm": a.height_mm, "max_tris": a.max_tris}, open(jp, "w"))
C.run_blender("clicker3d_blender.py", jp, a.blender)
from PIL import Image, ImageDraw
views = [("front", "FRONT (from -Y)"), ("side", "SIDE (from +X)"), ("top", "TOP"), ("iso", "3/4 view")]
sheet = Image.new("RGB", (1200, 1240), "white"); dr = ImageDraw.Draw(sheet)
for k, (v, lab) in enumerate(views):
    im = Image.open(os.path.join(WORK, f"orient_{v}.png")).convert("RGB")
    sheet.paste(im, ((k % 2) * 600, (k // 2) * 620 + 20)); dr.text(((k % 2) * 600 + 10, (k // 2) * 620 + 4), lab, fill=(0, 0, 0))
sheet.save(os.path.join(OUT, "Images", "orient.png"))
print(f"orient image: {os.path.join(OUT, 'Images', 'orient.png')} (front must face you, top up; else --rot)")
D = np.load(os.path.join(WORK, "model.npz")); V, F, RGB = D["V"], D["F"], D["rgb"].astype(float)
P = V[F]; HGT = V[:, 2].max()
print(f"model: {np.ptp(V[:, 0]):.1f} x {np.ptp(V[:, 1]):.1f} x {HGT:.1f} mm, {len(F)} triangles")
if a.prep:
    print("prep done: show orient.png to the user (which side is the front / up?)"); sys.exit(0)

# ======================= 2. colors: group the GLB colors into --colors filaments =======================
from scipy.cluster.vq import kmeans2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def lab(rgb):
    c = rgb / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)
area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
L = lab(RGB); rng = np.random.default_rng(7)
K = max(1, min(a.colors, 8))
if len(np.unique(RGB, axis=0)) <= 1:
    K = 1
    if a.colors > 1: print(f"WARNING colors: the model has ONE color only ({'#%02X%02X%02X' % tuple(int(x) for x in RGB[0])}). A GLB exported from a .blend "
                           f"whose materials render through Emission/toon nodes loses its colors: init with the .blend instead, or ASK the user")
if K > 1:
    pick = rng.choice(len(F), size=min(60000, len(F)), p=area / area.sum())
    cen, _ = kmeans2(L[pick], K, minit="++", seed=7, iter=30)
    lbl = np.argmin(((L[:, None, :] - cen[None]) ** 2).sum(2), 1)
else: lbl = np.zeros(len(F), int)
# smooth: majority of edge neighbours (3 passes), then tiny islands -> their neighbours
e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); fid = np.tile(np.arange(len(F)), 3)
key = e[:, 0] * (len(V) + 1) + e[:, 1]; o = np.argsort(key); ks, fs = key[o], fid[o]
same = ks[1:] == ks[:-1]; A, Bn = fs[:-1][same], fs[1:][same]
for _ in range(6):
    votes = np.zeros((len(F), K)); np.add.at(votes, (A, lbl[Bn]), 1); np.add.at(votes, (Bn, lbl[A]), 1)
    votes[np.arange(len(F)), lbl] += 1.5; lbl = votes.argmax(1)
for _ in range(8):
    keep = lbl[A] == lbl[Bn]
    g = coo_matrix((np.ones(keep.sum()), (A[keep], Bn[keep])), shape=(len(F), len(F)))
    nc, comp = connected_components(g, directed=False)
    csize = np.bincount(comp, weights=area); small = csize[comp] < 3.0         # islands under 3 mm2 -> neighbours (thin strips break up at 0.4)
    if not small.any(): break
    votes = np.zeros((len(F), K)); m = small[A] & ~small[Bn]; np.add.at(votes, (A[m], lbl[Bn[m]]), 1)
    m = small[Bn] & ~small[A]; np.add.at(votes, (Bn[m], lbl[A[m]]), 1)
    ch = small & (votes.sum(1) > 0); lbl[ch] = votes[ch].argmax(1)
NAMES = {"Black": "#1E1E1E", "White": "#F2F2F2", "Gray": "#8C8C8C", "Red": "#C8102E", "Orange": "#FF7F1F", "Yellow": "#F5D60A",
         "Green": "#2E9E44", "DarkGreen": "#1B5E20", "Blue": "#1F5FBF", "LightBlue": "#6EC1F0", "Navy": "#1A2A5A",
         "Purple": "#6A3FA0", "Pink": "#F49AC1", "Brown": "#6B4226", "Tan": "#C8A27A", "Skin": "#F3C9A8", "Gold": "#C9A227", "Beige": "#E8DCC0"}
NL = {n: lab(np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)]], float))[0] for n, h in NAMES.items()}
used = [k for k in range(K) if (lbl == k).any()]
order = sorted(used, key=lambda k: -area[lbl == k].sum())
FIL, HEX, slot_of = [], {}, {}
for k in order:
    mean = (RGB[lbl == k] * area[lbl == k, None]).sum(0) / area[lbl == k].sum()
    nm = min(NL, key=lambda n: ((NL[n] - lab(mean[None])[0]) ** 2).sum()); base_nm = nm; i = 2
    while nm in FIL: nm = f"{base_nm}{i}"; i += 1
    FIL.append(nm); HEX[nm] = "#%02X%02X%02X" % tuple(int(round(x)) for x in mean); slot_of[k] = len(FIL)
slots = np.array([slot_of[k] for k in lbl])
np.save(os.path.join(WORK, "labels.npy"), slots)
tot = area.sum()
print("colors: " + ", ".join(f"{n} {HEX[n]} {100 * area[slots == i + 1].sum() / tot:.0f}%" for i, n in enumerate(FIL)))
BODYC = a.body_color or FIL[0]
if BODYC not in FIL: die(f"--body-color {BODYC}: pick one of {FIL}")

# ======================= 3. where the socket goes: cut flat or plinth =======================
def section(zz):
    d = P[:, :, 2] - zz; s = np.sign(d); s[s == 0] = 1
    cross = (s.min(1) < 0) & (s.max(1) > 0)
    segs = []
    for t, dd in zip(P[cross], d[cross]):
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if (dd[i] < 0) != (dd[j] < 0):
                u = dd[i] / (dd[i] - dd[j]); q = t[i] + u * (t[j] - t[i]); pts.append((round(q[0], 4), round(q[1], 4)))
        if len(pts) == 2 and pts[0] != pts[1]: segs.append(pts)
    if not segs: return Polygon()
    g = unary_union(list(polygonize(MultiLineString(segs))))
    return C.filled(g.buffer(0)) if not g.is_empty else Polygon()
FT = FIT["face_cover"] + SW["socket_depth"]
need = SW["pocket"] / 2 + FIT["socket_wall"]
def fits_at(zz):
    s0 = section(zz)
    if s0.is_empty: return None
    c, how = C.socket_center(C.biggest(s0), SW, FIT)
    if c is None: return None
    s1 = section(zz + FT)
    sq = box(c[0] - need, c[1] - need, c[0] + need, c[1] + need)
    return (c, how, s0) if (not s1.is_empty and s1.contains(sq)) else None
mode = a.base; found = None
if a.body != "beam" and mode in ("auto", "cut"):
    if a.cut_mm is not None:
        found = fits_at(a.cut_mm); zc = a.cut_mm
        if not found: die(f"--cut-mm {a.cut_mm}: the socket does not fit there (section too small or not solid above)")
    else:
        for zc in np.arange(0.3, 0.35 * HGT, 0.5):
            found = fits_at(zc)
            if found: break
    if mode == "auto": mode = "cut" if found and zc <= 0.2 * HGT else "plinth"
    elif not found: die("base cut: no height in the lower 35% where the socket fits: use --base plinth")
if a.body == "beam":
    cxy = (P[:, :, :2].mean(1) * area[:, None]).sum(0) / tot
    post = Point(cxy).buffer(need * 2 ** 0.5 + 0.3, 64)          # round post around the square socket (corners sqrt 2)
    PH = FT + a.beam_post_mm; zc = None
    for zz in np.arange(0.2, 0.35 * HGT, 0.2):
        s0 = section(zz); s1 = section(zz + 1.0)
        if not s0.is_empty and not s1.is_empty and s0.contains(post.buffer(0.3)) and s1.contains(post): zc = float(zz); break
    if zc is None: die(f"beam: no height in the lower 35% where the model covers the d{2 * (need * 2 ** 0.5 + 0.3):.1f} post: --body cup")
    c = (float(cxy[0]), float(cxy[1])); how = "balance point"
    src = post; plinth = post; z0 = zc - PH; mode = "beam"
    print(f"base: beam post d{post.bounds[2] - post.bounds[0]:.1f} x {PH:.1f} mm (body color) under the model, model cut flat at "
          f"{zc:.1f} mm (removes {100 * zc / HGT:.0f}% of its height), socket at the {how}")
elif mode == "cut":
    c, how, s0 = found
    band = unary_union([section(zz) for zz in np.arange(zc, zc + FT + 0.01, 0.4)] + [s0])
    src = C.biggest(band); z0 = zc; plinth = None
    print(f"base: cut flat at {zc:.1f} mm above the model bottom (removes {100 * zc / HGT:.0f}% of its height), socket at the {how}")
else:
    low = P[:, :, 2].max(1) < 1.5
    foot = unary_union([section(0.3), unary_union([Polygon(t[:, :2]).buffer(0) for t in P[low][:4000]])]).buffer(0.2)
    cxy = (P[:, :, :2].mean(1) * area[:, None]).sum(0) / tot
    R = need * 1.415 + 1.0
    plinth = unary_union([foot, Point(cxy).buffer(R, 64)]).convex_hull.buffer(1.2, 32)
    c, how = C.socket_center(plinth, SW, FIT, want=tuple(cxy)); how = how.replace("given", "balance point")
    if c is None: die(how)
    src = plinth; z0 = -FT; zc = None
    print(f"base: plinth {plinth.bounds[2] - plinth.bounds[0]:.1f} x {plinth.bounds[3] - plinth.bounds[1]:.1f} x {FT:.1f} mm under the model "
          f"(model kept whole), socket at the {how}")

# ======================= 4. heights + body =======================
Z = C.stack(SW, FIT, FT)
C.print_stack(Z, SW, FIT, FT)
BD = C.beam2d(src, c, SW, FIT, Z, a.beam_bottom_mm, a.beam_curve) if mode == "beam" else C.body2d(src, c, SW, FIT, a.tab_angle, a.tab_shift)
pocket_f, stem_f = C.socket2d(SW, c)
hb = SW["hole"] / 2; pb = SW["clip_y"] / 2
hole_b = box(c[0] - hb, c[1] - hb, c[0] + hb, c[1] + hb); pocket_b = box(c[0] - pb, c[1] - pb, c[0] + pb, c[1] + pb)
bx0, by0, bx1, by1 = unary_union([BD["outer"], BD["ring"]]).bounds
capH = HGT - (zc or 0.0) + (FT if mode == "plinth" else PH if mode == "beam" else 0.0)
print(f"cap: {np.ptp(V[:, 0]):.1f} x {np.ptp(V[:, 1]):.1f} x {capH:.1f} mm, assembled height {Z['back_rest'] + capH:.1f} mm")
if mode == "beam":
    print(f"body: beam d{2 * BD['r_top']:.1f} top -> d{2 * BD['r_bot']:.1f} bottom x {Z['rim']:.1f} mm (curve {a.beam_curve:g}, post gap {FIT['gap']:g}, "
          f"wall {FIT['wall']:g} at the top), no loop; pressed: model {a.beam_post_mm + FT - FIT['insert'] - SW['travel']:.1f} mm above the rim")
else:
    print(f"body: {bx1 - bx0:.2f} x {by1 - by0:.2f} x {Z['rim']:.1f} mm (cup gap {FIT['gap']:g}, wall {FIT['wall']:g}), loop d{FIT['loop_id']:g} hole")
from shapely.ops import polylabel
lr = BD["logo_region"]; lc = lr.centroid if lr.contains(lr.centroid) else polylabel(C.biggest(lr), 0.1)
LOGO = None if a.no_logo or lr.is_empty else {"text": C.LOGO_TEXT, "region": C.coords(lr), "center": [lc.x, lc.y],
                                              "depth": FIT["logo_depth"], "min_cap": FIT["logo_min_cap"]}
C.layout_png(os.path.join(OUT, "Images", "layout.png"), BD["outer"], BD["cavity"], BD["ring"],
             [((200, 200, 205), src)], c, SW, f"cap base outline (light), body grey, cavity white, blue = switch hole")
T = C.tris
big = box(-500, -500, 500, 500)
job = {"mode": "build", "name": NAME, "base": BASE, "out": OUT, "hex": HEX, "filaments": FIL, "base_color": BODYC, "body_color": BODYC,
       "z": Z, "sw": SW, "fit": FIT, "face_t": FT, "center": list(c), "back_z": z0, "base_mode": mode, "voxel": a.voxel,
       "big_box": T(big, 1000), "plinth": T(plinth, 1.0) if plinth is not None else None,
       "outer": T(BD["outer"], 2.0, 0.04), "ring": T(BD["ring"]) if mode != "beam" else [], "cavity": T(BD["cavity"], 2.0, 0.04),
       "pocket_b": T(pocket_b), "hole_b": T(hole_b), "pocket_f": T(pocket_f, 0.5), "stem_f": T(stem_f, 0.3),
       "wall_pt": list(BD["wall_pt"]), "loop_c": list(BD["loop_c"]) if BD["loop_c"] else None, "logo": LOGO, "save_blend": not a.dry_run,
       "cut_z": zc, "beam": {"r_top": BD["r_top"], "r_bot": BD["r_bot"], "curve": a.beam_curve} if mode == "beam" else None}
jp = os.path.join(WORK, f"{NAME}_job.json"); json.dump(job, open(jp, "w"))
out = C.run_blender("clicker3d_blender.py", jp, a.blender)
import re
if any(ln.startswith("@@ probe") and ln.endswith("FAIL") for ln in out.splitlines()): die("a probe FAILED (see above)")
if any(re.search(r"nonmanifold [1-9]|degenerate [1-9]", ln) for ln in out.splitlines()): die("non-manifold / degenerate part (see @@ part lines)")
ov = float(re.search(r"BL overhang (\d+)", out).group(1))
SUP = a.supports == "on" or (a.supports == "auto" and ov > 40)
print(f"SUPPORTS: {'ON (tree)' if SUP else 'off'} for the cap (overhang {ov:.0f} mm2{', --supports ' + a.supports if a.supports != 'auto' else ', auto: on above 40'})")
if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (orient, layout, preview_front/angle/section/bottom/print). No 3MF written.")
    sys.exit(0)

# ======================= 5. 3MF: plate 1 Cap (painted), plate 2 Body =======================
mesh = json.load(open(os.path.join(WORK, f"{NAME}_mesh.json"))); parts = mesh["parts"]
groups = [("Cap", [i for i, p in enumerate(parts, 1) if p["object"] == "Cap"], "Cap"),
          ("Body", [i for i, p in enumerate(parts, 1) if p["object"] == "Body"], "Body")]
seed = os.path.join(WORK, f"{BASE}_seed.3mf")
C.write_seed(seed, NAME, BASE, parts, groups, FIL, HEX)
sets = {f"{BASE} - Cap": C.support_on(FIL.index(BODYC) + 1) if SUP else dict(C.NOSUP), f"{BASE} - Body": dict(C.NOSUP)}
outs = C.optimize(seed, OUT, BASE, a.printers, ["0.4"], sets, len(FIL), a.force, C.SUPPORT_GLOBAL if SUP else None)
print("filaments: " + ", ".join(f"{i + 1}={n} {HEX[n]}" for i, n in enumerate(FIL)))
json.dump({"name": NAME, "mode": "3d", "model": os.path.abspath(a.model), "base": mode, "body": a.body, "switch": a.switch, "rot": rot,
           "cap_mm": [float(np.ptp(V[:, 0])), float(np.ptp(V[:, 1])), capH], "body_mm": [bx1 - bx0, by1 - by0, Z["rim"]], "z": Z,
           "filaments": FIL, "hex": HEX, "body_color": BODYC, "supports": SUP, "overhang_mm2": ov, "outputs": outs,
           "assign": dict([(f"Cap {n}", i + 1) for i, n in enumerate(FIL)] + [("Body", FIL.index(BODYC) + 1)]),
           "args": sys.argv[1:]}, open(os.path.join(WORK, "build.json"), "w"), indent=1)
