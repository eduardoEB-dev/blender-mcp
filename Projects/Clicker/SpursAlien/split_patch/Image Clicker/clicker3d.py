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
import argparse, json, math, os, sys
import shapely, shapely.affinity
import numpy as np
from shapely.geometry import MultiLineString, Point, Polygon, box
from shapely import make_valid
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
ap.add_argument("--logo", action="store_true", help="engrave 'TryCatch Designs' under the body: ONLY when the user says the design goes FREE on MakerWorld (default off: sold designs)")
ap.add_argument("--body", default="cup", choices=["cup", "beam"], help="cup (follows the base + keyring loop) or beam (flared round stand)")
ap.add_argument("--beam-bottom-mm", type=float, default=40.0, help="beam: bottom diameter (default 40)")
ap.add_argument("--beam-curve", type=float, default=2.2, help="beam: flare shape, 1 = straight cone, higher = more bell (default 2.2)")
ap.add_argument("--beam-post-mm", type=float, default=1.0, help="beam: post this much taller than the socket needs = clearance under the model when pressed")
ap.add_argument("--supports", default="auto", choices=["auto", "on", "off"], help="cap supports (auto: on when overhang > 40 mm2)")
ap.add_argument("--split", default="none", help="split the cap at this z into two halves with locating pins: none | auto | <mm> (auto = widest section; no supports needed)")
ap.add_argument("--split-joint", default="biscuits", choices=["biscuits", "pins"], help="split halves joint: 2 printed biscuits (default) or 3 filament pin holes")
ap.add_argument("--badge", help='beam only: separate flat badge with this text (e.g. "AREA 51"), glued into a shallow pocket on the beam front')
ap.add_argument("--badge-cap", type=float, default=6.0, help="badge letter height, mm (default 6)")
ap.add_argument("--badge-color", default="Black", help="badge letter color (a cap color name; plate = body color)")
ap.add_argument("--separate", help='3D: model object (name part, e.g. "Alien Head") printed as its own part (plate 3), chin glued into a shallow pocket in the cap top')
ap.add_argument("--head-svg", help="with --separate: SVG art (e.g. eyes) projected onto the part's front as a raised part in its own color (crisp edge); "
                                    "the part prints one solid color. Placed/sized where the model's other colors are now")
ap.add_argument("--head-svg-color", help="art color (default: the part's 2nd color, e.g. Black eyes)")
ap.add_argument("--head-svg-raise", type=float, default=0.6, help="art height above the surface, mm (default 0.6)")
ap.add_argument("--head-svg-width", type=float, help="art width, mm (default: fit the painted area)")
ap.add_argument("--cap-svg-top", help="cap paint from an SVG layer set (SVG Creation Final\\<Name> folder, one SVG per color): canvas = the cap's full XY "
                                       "(square, centered), seen from the top. Mesh is cut along the art's edges = crisp paint borders; shape unchanged")
ap.add_argument("--cap-svg-bottom", help="same for the cap underside, seen THROUGH from the top (not mirrored)")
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
           "height_mm": a.height_mm, "max_tris": a.max_tris, "separate": [a.separate] if a.separate else []}, open(jp, "w"))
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

# ======================= separate part (optional): own print part, its triangles leave the cap =======================
SEP = D["sep"] if "sep" in D.files else np.zeros(len(F), np.int64)
if a.separate:
    if not SEP.any(): die(f"--separate {a.separate}: no triangles tagged (object name not in the model?)")
    hs = SEP == 1
    def _compact(Fs):
        u, inv = np.unique(Fs, return_inverse=True); return V[u], inv.reshape(-1, 3)
    Vc, Fc = _compact(F[~hs]); Vh, Fh = _compact(F[hs])
    np.savez_compressed(os.path.join(WORK, "model_cap.npz"), V=Vc, F=Fc, rgb=D["rgb"][~hs], sep=np.zeros(len(Fc), np.int64))
    np.save(os.path.join(WORK, "labels_cap.npy"), slots[~hs])
    np.savez_compressed(os.path.join(WORK, "head.npz"), V=Vh, F=Fh); np.save(os.path.join(WORK, "labels_head.npy"), slots[hs])
    PH_ = P[hs]; SH_ = slots[hs]                                         # separate part triangles (model frame) + their color slots
    F, RGB, P, area, slots = F[~hs], RGB[~hs], P[~hs], area[~hs], slots[~hs]
    HGT = P[:, :, 2].max(); tot = area.sum()
    print(f"separate: '{a.separate}' {int(hs.sum())} triangles -> own part; cap {len(F)} triangles, cap height {HGT:.1f} mm")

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
    ps = [p.buffer(0) for p in polygonize(MultiLineString(segs))]
    ps = [p for p in ps if not p.is_empty and p.area > 1e-9]
    if not ps: return Polygon()
    g = unary_union(ps).buffer(0)
    return C.filled(g) if not g.is_empty else Polygon()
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
LOGO = None if a.no_logo or not a.logo or lr.is_empty else {"text": C.LOGO_TEXT, "region": C.coords(lr), "center": [lc.x, lc.y],
                                              "depth": FIT["logo_depth"], "min_cap": FIT["logo_min_cap"]}
C.layout_png(os.path.join(OUT, "Images", "layout.png"), BD["outer"], BD["cavity"], BD["ring"],
             [((200, 200, 205), src)], c, SW, f"cap base outline (light), body grey, cavity white, blue = switch hole")
# ======================= badge (optional, beam only): flat printed plate + letters, glued into a beam pocket =======================
BADGE = None
if a.badge:
    if mode != "beam": die("--badge needs --body beam")
    if a.badge_color not in FIL: die(f"--badge-color {a.badge_color}: pick one of {FIL}")
    BT, BINK, BPOCK, BCLR, BPX, BPY, BRAD = 0.6, 0.4, 0.4, 0.15, 1.2, 1.0, 1.5   # thick, letter depth, pocket depth, gap/side, pads, corner
    txt = C.text_polys(a.badge, a.badge_cap); tx0, ty0, tx1, ty1 = txt.bounds
    txt = shapely.affinity.translate(txt, -(tx0 + tx1) / 2, -(ty0 + ty1) / 2)
    bw, bh = tx1 - tx0 + 2 * BPX, ty1 - ty0 + 2 * BPY
    plate_b = box(-bw / 2 + BRAD, -bh / 2 + BRAD, bw / 2 - BRAD, bh / 2 - BRAD).buffer(BRAD, 16)
    zc_b = Z["rim"] / 2
    if bh > Z["rim"] - 2.0: die(f"--badge: plate {bh:.1f} mm tall does not fit the {Z['rim']:.1f} mm beam (1 mm margins): smaller --badge-cap")
    r_mid = BD["r_top"] + (BD["r_bot"] - BD["r_top"]) * (1.0 - zc_b / Z["rim"]) ** a.beam_curve
    if bw / r_mid > math.radians(150): die(f"--badge: {bw:.1f} mm wraps more than 150 deg of the beam: shorter text or smaller --badge-cap")
    thin_t = C.thin_lost(txt); thin_g = C.thin_lost(plate_b.difference(txt))
    print(f"badge: '{a.badge}' plate {bw:.1f} x {bh:.1f} x {BT:g} mm (body color), letters {a.badge_cap:g} mm {a.badge_color} inlaid {BINK:g} deep, "
          f"prints flat face down; beam pocket {BPOCK:g} deep (+{BCLR:g}/side) centered at z {zc_b:.1f} on the front, arc {math.degrees(bw / r_mid):.0f} deg")
    print(f"badge thin: letters {100 * thin_t:.0f}% / gaps {100 * thin_g:.0f}% narrower than 0.45 mm" + ("  THIN WARN" if max(thin_t, thin_g) > 0.06 else ""))
    mir = lambda g: shapely.affinity.scale(g, -1, 1, origin=(0, 0))       # face down: mirrored when seen from above
    BADGE = {"plate": C.tris(mir(plate_b), 0.5), "text": C.tris(mir(txt), 0.5), "pocket": C.tris(plate_b.buffer(BCLR, 16), 0.5),
             "thick": BT, "ink": BINK, "pocket_d": BPOCK, "proud": BT - BPOCK, "zc": zc_b, "color": a.badge_color,
             "beam": {"r_top": BD["r_top"], "r_bot": BD["r_bot"], "curve": a.beam_curve, "rim": Z["rim"]}}
# ======================= split (optional, cap halves + filament pins) =======================
if a.split != "none":
    lo = (zc + 2.0) if zc is not None else 2.0
    if a.split == "auto":
        zcand = [round(lo + 0.05 * k, 1) for k in range(1, int((HGT - 2.0 - lo) / 0.05))]
        def _area(zz):
            try: return section(zz).area
            except Exception:
                try: return make_valid(section(zz)).area
                except Exception: return 0.0
        best = max(zcand, key=_area)
        zs = round(best, 1)
        print(f"split: widest at {zs} mm ({section(zs).area:.1f} mm2)")
    else:
        zs = float(a.split)
    if not (lo < zs < HGT - 2.0):
        die(f"--split {a.split}: z must be above {lo:.1f} and below {HGT - 2.0:.1f} mm")
    def _sect(zz):
        try: s = section(zz)
        except Exception: s = None
        if s is not None and not s.is_empty and not s.is_valid:
            try: s = make_valid(s)
            except Exception: s = None
        return s if s is not None else Polygon()
    if a.split_joint == "biscuits":
        import cap_joint as CJ
        band = _sect(zs - CJ.REACH)
        for k in range(1, 8): band = band.intersection(_sect(zs - CJ.REACH + 2 * CJ.REACH * k / 7))
        if band.is_empty: die(f"--split {a.split}: halves thinner than {CJ.REACH:.1f} mm at z={zs:.1f} mm: no room for biscuits")
        band = C.biggest(band); avoid = None
        if z0 + SW["socket_depth"] > zs - CJ.REACH: avoid = box(c[0] - need, c[1] - need, c[0] + need, c[1] + need)
        bisc, br = CJ.place(band, (band.centroid.x, band.centroid.y), avoid)
        if not bisc: die(f"--split {a.split}: no room for 2 biscuits at z={zs:.1f} mm (try --split-joint pins)")
        pins = []
        print(f"biscuits: 2 ({bisc[0]['len']:g} + {bisc[1]['len']:g} long) x {CJ.BH:.1f} x {CJ.BT:g} mm, slots {CJ.DEPTH + CJ.ROOF:.1f} deep per half at r {br:.1f} mm, different lengths = fits one way only")
    else:
        band = _sect(zs - 3.5)
        for zz in (zs - 1.5, zs, zs + 1.5, zs + 3.5):
            band = band.intersection(_sect(zz))
            if band.is_empty: break
        if not band.is_empty: band = band.buffer(-2.5)
        if band.is_empty:
            die(f"--split {a.split}: halves too thin for 3.0 mm pins at z={zs:.1f} mm")
        if band.geom_type == "MultiPolygon":
            band = C.biggest(band)
        sock_sq = box(c[0] - need, c[1] - need, c[0] + need, c[1] + need).buffer(2.2)
        pts = list(band.exterior.coords)
        if len(pts) < 3:
            die(f"--split {a.split}: pin band outline too small at z={zs:.1f} mm")
        cand, step = [], max(1, int(len(pts) / 600))
        for i in range(0, len(pts) - 1, step):
            p = (pts[i][0], pts[i][1])
            if not sock_sq.contains(Point(p)):
                cand.append(p)
        if not cand:
            die(f"--split {a.split}: no room for 3 pins at z={zs:.1f} mm (socket square in the way)")
        bc = (sum(p[0] for p in cand) / len(cand), sum(p[1] for p in cand) / len(cand))
        def _ang(p): return math.atan2(p[1] - bc[1], p[0] - bc[0])
        pin0 = min(cand, key=lambda p: p[1])
        pins = [pin0]
        for tgt_deg in (120.0, 240.0):
            tgt_rad = tgt_deg * math.pi / 180.0
            best = min(cand, key=lambda p: abs(_ang(p) - _ang(pin0) - tgt_rad) % (2 * math.pi) - math.pi)
            pins.append(best)
        if not all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= 8.0 ** 2 for i, p in enumerate(pins) for q in pins[i + 1:]):
            die(f"--split {a.split}: could not place 3 pins >= 8 mm apart at z={zs:.1f} mm")
        print(f"split: pin band area {band.area:.0f} mm2, pins at r {math.hypot(pins[0][0] - bc[0], pins[0][1] - bc[1]):.0f} {math.hypot(pins[1][0] - bc[0], pins[1][1] - bc[1]):.0f} {math.hypot(pins[2][0] - bc[0], pins[2][1] - bc[1]):.0f} mm")
    split_z = float(zs)
    pin_d, pin_depth = 1.9, 3.0
    # post (FT/PH) belongs to the BOTTOM half only; top = HGT - zs, no post
    h1 = HGT - zs
    h2 = zs + (FT if mode == "plinth" else PH if mode == "beam" else 0.0)
    print(f"split: at {zs:.1f} mm (top half {h1:.1f} mm, bottom half {h2:.1f} mm incl. post), {'2 biscuits' if a.split_joint == 'biscuits' else f'3 pins d{pin_d:.1f} x {pin_depth:.1f} (filament)'}, superglue")
    split_params = {"z": split_z, "pins": [list(p) for p in pins], "pin_d": pin_d, "pin_depth": pin_depth,
                    "biscuits": bisc if a.split_joint == "biscuits" else None}
else:
    split_params = None
    split_z = None
    pins = []

# ---- separate part: shallow pocket in the cap top where its chin sits (flat-cut chin, glued) ----
HEAD = None
if a.separate:
    zmin_h = PH_[:, :, 2].min()
    chin = PH_[PH_[:, :, 2].min(1) < zmin_h + 1.0][:, :, :2].reshape(-1, 2).mean(0)
    def _cr(p, q, r): return (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0])
    ch = np.broadcast_to(chin, P[:, 0, :2].shape)                            # cap triangles whose top view contains the chin point
    d1, d2, d3 = _cr(P[:, 0, :2], P[:, 1, :2], ch), _cr(P[:, 1, :2], P[:, 2, :2], ch), _cr(P[:, 2, :2], P[:, 0, :2], ch)
    near = (((d1 >= 0) & (d2 >= 0) & (d3 >= 0)) | ((d1 <= 0) & (d2 <= 0) & (d3 <= 0))) & (np.abs(_cr(P[:, 0, :2], P[:, 1, :2], P[:, 2, :2])) > 1e-9)
    if not near.any(): die(f"--separate {a.separate}: no cap surface under its chin (xy {chin[0]:.1f}, {chin[1]:.1f})")
    z_pad = float(P[near][:, :, 2].max()); z_cut = z_pad - 1.2
    P_cap = P; P = PH_; hsec = section(z_pad); P = P_cap                   # section() reads the global P
    if hsec.is_empty: die(f"--separate {a.separate}: it does not reach down to the cap top (z {z_pad:.1f})")
    hsec = C.biggest(hsec); pk = hsec.buffer(0.15, 16)
    if split_z is not None and z_cut - 0.5 < split_z: die(f"--separate: pocket bottom z {z_cut:.1f} too close to the split z {split_z:.1f}")
    print(f"separate: '{a.separate}' flat-cut at z {z_cut:.1f}, pocket {pk.bounds[2] - pk.bounds[0]:.1f} x {pk.bounds[3] - pk.bounds[1]:.1f} mm, "
          f"{z_pad - z_cut:.1f} deep (+0.15/side) in the cap top at z {z_pad:.1f}, glued")
    HEAD = {"file": os.path.join(WORK, "head.npz"), "labels": os.path.join(WORK, "labels_head.npy"), "pocket": C.tris(pk, 0.5),
            "z_cut": z_cut, "z_pad": z_pad, "c": [hsec.centroid.x, hsec.centroid.y]}
if a.head_svg:                                       # art (eyes) = SVG projected along the head's front, raised part in its own color
    if not a.separate: die("--head-svg needs --separate")
    if not os.path.isfile(a.head_svg): die(f"--head-svg {a.head_svg}: file not found")
    ah = 0.5 * np.linalg.norm(np.cross(PH_[:, 1] - PH_[:, 0], PH_[:, 2] - PH_[:, 0]), axis=1)
    skin = int(np.bincount(SH_, weights=ah).argmax()); art = SH_ != skin
    if not art.any(): die("--head-svg: the part has one color only, nothing marks where the art goes")
    cc = PH_.mean(1); hc = (cc * ah[:, None]).sum(0) / ah.sum(); ec = (cc[art] * ah[art, None]).sum(0) / ah[art].sum()
    dv = np.array([ec[0] - hc[0], ec[1] - hc[1], 0.0]); dv /= np.linalg.norm(dv); rt = np.cross(-dv, [0.0, 0.0, 1.0])
    pa = PH_[art].reshape(-1, 3); u, v = pa @ rt, pa[:, 2]
    uc, vc = (u.min() + u.max()) / 2, (v.min() + v.max()) / 2
    org = hc + rt * (uc - hc @ rt); org[2] = vc                           # art center, on the plane through the head center
    acol = a.head_svg_color or FIL[int(np.bincount(SH_[art], weights=ah[art]).argmax()) - 1]
    if acol not in FIL: die(f"--head-svg-color {acol}: pick one of {FIL}")
    HEAD["art"] = {"svg": os.path.abspath(a.head_svg), "color": acol, "skin": FIL[skin - 1], "org": org.tolist(), "dir": dv.tolist(), "right": rt.tolist(),
                   "w": float(a.head_svg_width or np.ptp(u)), "h": float(np.ptp(v)) if not a.head_svg_width else 1e9, "raise": a.head_svg_raise}
    print(f"head art: '{os.path.basename(a.head_svg)}' {acol}, raised {a.head_svg_raise:g} mm, fit {HEAD['art']['w']:.1f} x {np.ptp(v):.1f} mm "
          f"(painted area), facing ({dv[0]:.2f}, {dv[1]:.2f}); part prints solid {FIL[skin - 1]}")

CAPSVG = {}
for side, pth in (("top", a.cap_svg_top), ("bottom", a.cap_svg_bottom)):    # crisp cap paint: one color partition per side (cap_svg.py)
    if not pth: continue
    if not os.path.exists(pth): die(f"--cap-svg-{side} {pth}: not found")
    import cap_svg
    fn = os.path.join(WORK, f"cap_svg_{side}.npz")
    lo, hi = P[:, :, :2].reshape(-1, 2).min(0), P[:, :, :2].reshape(-1, 2).max(0)
    print(cap_svg.build(pth, FIL, float((hi - lo).max()), fn, side, (lo + hi) / 2)); CAPSVG[side] = fn

T = C.tris
big = box(-500, -500, 500, 500)
job = {"mode": "build", "name": NAME, "base": BASE, "out": OUT, "hex": HEX, "filaments": FIL, "base_color": BODYC, "body_color": BODYC,
       "z": Z, "sw": SW, "fit": FIT, "face_t": FT, "center": list(c), "back_z": z0, "base_mode": mode, "voxel": a.voxel,
       "big_box": T(big, 1000), "plinth": T(plinth, 1.0) if plinth is not None else None,
       "outer": T(BD["outer"], 2.0, 0.04), "ring": T(BD["ring"]) if mode != "beam" else [], "cavity": T(BD["cavity"], 2.0, 0.04),
       "pocket_b": T(pocket_b), "hole_b": T(hole_b), "pocket_f": T(pocket_f, 0.5), "stem_f": T(stem_f, 0.3),
       "wall_pt": list(BD["wall_pt"]), "loop_c": list(BD["loop_c"]) if BD["loop_c"] else None, "logo": LOGO, "save_blend": not a.dry_run,
       "cut_z": zc, "beam": {"r_top": BD["r_top"], "r_bot": BD["r_bot"], "curve": a.beam_curve} if mode == "beam" else None,
        "split": split_params, "badge": BADGE, "head": HEAD, "cap_svg": CAPSVG}
if a.separate: job.update(model_file=os.path.join(WORK, "model_cap.npz"), labels_file=os.path.join(WORK, "labels_cap.npy"))
jp = os.path.join(WORK, f"{NAME}_job.json"); json.dump(job, open(jp, "w"))
out = C.run_blender("clicker3d_blender.py", jp, a.blender)
SPLIT_Z = split_z
import re
if any(ln.startswith("@@ probe") and ln.endswith("FAIL") for ln in out.splitlines()): die("a probe FAILED (see above)")
if any(re.search(r"nonmanifold [1-9]|degenerate [1-9]", ln) for ln in out.splitlines()): die("non-manifold / degenerate part (see @@ part lines)")
if SPLIT_Z is not None:
    m = re.search(r"BL overhang top (\d+) mm2, bottom (\d+)", out)
    t, b = int(m.group(1)), int(m.group(2))
    ov = t + b
    SUP = a.supports == "on"
    print(f"SUPPORTS: {'ON (tree, --supports on)' if SUP else 'off (split)'}" + (", overhang top %d bottom %d mm2" % (t, b)))
    if t > 40 or b > 40:
        print(f"WARNING: split half overhang top {t} bottom {b} mm2 (> 40)")
else:
    ov = float(re.search(r"BL overhang total (\d+)", out).group(1))
    SUP = a.supports == "on" or (a.supports == "auto" and ov > 40)
    print(f"SUPPORTS: {'ON (tree)' if SUP else 'off'} for the cap (overhang {ov:.0f} mm2{', --supports ' + a.supports if a.supports != 'auto' else ', auto: on above 40'})")
SUP_H = False
if HEAD:
    oh = int(re.search(r"BL head overhang (\d+)", out).group(1))
    SUP_H = a.supports == "on" or (a.supports == "auto" and oh > 40)
    print(f"SUPPORTS head: {'ON (tree)' if SUP_H else 'off'} (overhang {oh} mm2, prints upright on its flat chin, plate 3)")
if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (orient, layout, preview_front/angle/section/bottom/print). No 3MF written.")
    sys.exit(0)

# ======================= 5. 3MF: plate 1 Cap (painted), plate 2 Body =======================
mesh = json.load(open(os.path.join(WORK, f"{NAME}_mesh.json"))); parts = mesh["parts"]
if any(p["object"] in ("CapB", "CapT") for p in parts):
    for key, sgn in (("CapB", -1), ("CapT", 1)):
        rs = [p for p in parts if p["object"] == key]
        xs = [v[0] for r in rs for v in r["vertices"]]
        dx = sgn * ((max(xs) - min(xs)) / 2 + 4.0)
        for r in rs:
            r["vertices"] = [[x + dx, y, z] for x, y, z in r["vertices"]]
            r["object"] = "Cap"
if any(p["object"] == "Badge" for p in parts):      # badge goes on plate 1 (multi-color anyway), in front of the cap (-Y)
    cy0 = min(v[1] for p in parts if p["object"] == "Cap" for v in p["vertices"])
    by1 = max(v[1] for p in parts if p["object"] == "Badge" for v in p["vertices"])
    for p in parts:
        if p["object"] == "Badge":
            p["vertices"] = [[x, y + cy0 - 4.0 - by1, z] for x, y, z in p["vertices"]]; p["object"] = "Cap"
if any(p["object"] == "Biscuits" for p in parts):   # biscuits go on plate 2 (one color), in front of the body (-Y)
    cy0 = min(v[1] for p in parts if p["object"] == "Body" for v in p["vertices"])
    by1 = max(v[1] for p in parts if p["object"] == "Biscuits" for v in p["vertices"])
    for p in parts:
        if p["object"] == "Biscuits":
            p["vertices"] = [[x, y + cy0 - 5.0 - by1, z] for x, y, z in p["vertices"]]; p["object"] = "Body"
groups = [("Cap", [i for i, p in enumerate(parts, 1) if p["object"] == "Cap"], "Cap"),
          ("Body", [i for i, p in enumerate(parts, 1) if p["object"] == "Body"], "Body")] + (
          [("Head", [i for i, p in enumerate(parts, 1) if p["object"] == "Head"], "Head")] if HEAD else [])
seed = os.path.join(WORK, f"{BASE}_seed.3mf")
C.write_seed(seed, NAME, BASE, parts, groups, FIL, HEX)
sets = {f"{BASE} - Cap": C.support_on(FIL.index(BODYC) + 1) if SUP else dict(C.NOSUP), f"{BASE} - Body": dict(C.NOSUP)}
if HEAD: sets[f"{BASE} - Head"] = C.support_on(FIL.index(BODYC) + 1) if SUP_H else dict(C.NOSUP)
outs = C.optimize(seed, OUT, BASE, a.printers, ["0.4"], sets, len(FIL), a.force, C.SUPPORT_GLOBAL if SUP or SUP_H else None)
print("filaments: " + ", ".join(f"{i + 1}={n} {HEX[n]}" for i, n in enumerate(FIL)))
json.dump({"name": NAME, "mode": "3d", "model": os.path.abspath(a.model), "base": mode, "body": a.body, "switch": a.switch, "rot": rot,
           "cap_mm": [float(np.ptp(V[:, 0])), float(np.ptp(V[:, 1])), capH], "body_mm": [bx1 - bx0, by1 - by0, Z["rim"]], "z": Z,
           "filaments": FIL, "hex": HEX, "body_color": BODYC, "supports": SUP, "overhang_mm2": ov, "logo": LOGO is not None, "outputs": outs,
           "badge": a.badge, "split_joint": a.split_joint if a.split != "none" else None, "separate": a.separate, "head_supports": SUP_H,
           "assign": dict([(f"Cap {n}", i + 1) for i, n in enumerate(FIL)] + [("Body", FIL.index(BODYC) + 1)]
                          + ([("Badge", FIL.index(BODYC) + 1), ("Badge Text", FIL.index(a.badge_color) + 1)] if BADGE else [])
                          + ([(f"Head {n}", i + 1) for i, n in enumerate(FIL)] if HEAD else [])
                          + ([("Head Art", FIL.index(HEAD["art"]["color"]) + 1)] if HEAD and HEAD.get("art") else [])),
           "args": sys.argv[1:]}, open(os.path.join(WORK, "build.json"), "w"), indent=1)
