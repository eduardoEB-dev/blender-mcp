"""GIRL step 1 (system python, shapely): print-scale outlines for gb_girl.py (user 2026-12-14: v2 dress = torso, printed separately, 2-colour trim, closed happy eyes, bow ~0.7 moved in).
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_girl_prep.py [out_root]
In : Work/gb_boy_shapes.json (mouth + boy bow, print mm), Work/gb_mesh.npz (front-facing head region for the bow).
Out: Work/gb_girl_shapes.json (PRINT mm, x = mesh x, z = mesh z, same frame as gb_boy_shapes).
  parts  : mouth (as boy), eye_L / eye_R (happy arc + 2 lashes), bow (boy bow x BOW_S, rot BOW_ROT, top-left of head) -> piece + slot (+GAP)
  erase  : old bumps to shave flush (eyes, neck bow, 2 buttons) = boy slot + ERASE
  dress  : v4 = new torso, art from the sanitizer-holder girl SVGs (red bodice / skirt / lower ruffle, white collar / buttons / ruffle),
           mapped onto the trophy torso (bodice fills the arm + neck glue faces, skirt squashed to clear the leg icing); grooves = art black lines
  bow_map: similarity boy bow -> girl bow (gb_girl.py copies the boy bow's dome heights through it)."""
import sys, json, math, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
B = json.load(open(OUT + "Work/gb_boy_shapes.json")); K, GAP = B["K"], B["gap"]; BP = B["parts"]
ICE_MODE = "right"      # head icing: "right" = v5.5 customer pick (short strip bow knot -> right edge, = v5.2 widened); "front" = v5.4 (whole front, bow moved up)
ERASE, ERASE_EYE, TRIM_IN, BOW_S, BOW_ROT, BOW_MARGIN = 0.3, 1.5, 0.45, 0.7, 35.0, (1.2 if ICE_MODE == "right" else 0.8)      # print mm / deg
poly = lambda r: Polygon(r).buffer(0)
def ring(g):
    g = g.simplify(0.01); return [[round(x, 4), round(z, 4)] for x, z in list(g.exterior.coords)[:-1]]
parts, erase = {}, {}
def add(name, colour, g, **kw):
    assert g.geom_type == "Polygon" and g.is_valid, (name, g.geom_type)
    parts[name] = dict(colour=colour, kind="flat", piece=ring(g), slot=ring(g.buffer(GAP, join_style=1)), area=round(g.area, 2),
                       size=[round(g.bounds[2] - g.bounds[0], 2), round(g.bounds[3] - g.bounds[1], 2)], **kw)
# mouth v5.2 (user 2026-12-15: thinner): same smile centreline as the boy mouth (arc fitted to its outline: R 4.95, +-67.8 deg, centre z 12.94), band MOUTH_W
MOUTH_W = 1.3
_a = np.radians(np.linspace(-90 - 67.8, -90 + 67.8, 80)); mouth_g = LineString(np.c_[4.95 * np.cos(_a), 12.94 + 4.95 * np.sin(_a)]).buffer(MOUTH_W / 2, cap_style=1)
add("mouth", "Black", mouth_g, dome="synth")
erase["mouth"] = ring(poly(BP["mouth"]["slot"]).buffer(1.0, join_style=1))   # v5.2: old wide mouth shaved (new thin one cut fresh)
for n in ("eye_L", "eye_R", "bow", "button_top", "button_bot"):      # eyes: old bump has a ~0.15 groove ring out to r ~4.3 -> wider
    erase[n] = ring(poly(BP[n]["slot"]).buffer(ERASE_EYE if n.startswith("eye") else ERASE, join_style=1))

# ---- happy closed eyes (ref GirlWithDress.gif): arc opening down + 2 lashes on the outer end. raw mm -> x K ----
def happy_eye(cx, cz, side):                      # side -1 = viewer's left eye (lashes point -x)
    R, W = 3.4, 1.7                               # raw: arc centreline radius, band width (print 1.31 = 3 lines of 0.4)
    a = np.radians(np.linspace(18, 162, 60)); c = (cx, cz - 1.6)
    arc = LineString(np.c_[c[0] + R * np.cos(a), c[1] + R * np.sin(a)]).buffer(W / 2, cap_style=1)
    ao = np.radians(18 if side > 0 else 162); ex, ez = c[0] + R * np.cos(ao), c[1] + R * np.sin(ao)   # outer end of the arc
    lashes = []
    for ang, L in ((35, 2.0), (5, 1.8)):           # deg below the outward horizontal
        t = np.radians(ang); dx, dz = side * np.cos(t), np.sin(t)
        lashes.append(LineString([(ex - side * 0.3, ez + 0.4), (ex + dx * L, ez + 0.4 + dz * L * 0.9)]).buffer(0.6, cap_style=1))   # 1.2 raw wide = 0.93 print
    g = unary_union([arc] + lashes).buffer(0.25, join_style=1).buffer(-0.25, join_style=1)
    return affinity.scale(g, K, K, origin=(0, 0))
for n, side in (("eye_L", -1), ("eye_R", 1)):
    c = poly(BP[n]["piece"]).centroid; add(n, "Black", happy_eye(c.x / K, c.y / K, side), dome="synth", dome_h=1.15)

# ---- bow: boy bow x BOW_S, rotated, placed as far top-left (-x, +z) as the front-facing head allows ----
d = np.load(OUT + "Work/gb_mesh.npz"); V, F = d["v"], d["f"]; a = V[F]; nrm = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12; cen = a.mean(1)
fr = (nrm[:, 1] < -0.55) & (cen[:, 1] < 0) & (cen[:, 2] > 15); pts = cen[fr][:, [0, 2]] * K
zb = np.arange(pts[:, 1].min(), pts[:, 1].max(), 0.5); lo, hi = [], []
for z in zb:
    m = np.abs(pts[:, 1] - z) < 0.3
    if m.sum() > 5: lo.append((pts[m, 0].min(), z)); hi.append((pts[m, 0].max(), z))
head_front = Polygon(lo + hi[::-1]).buffer(0).buffer(-BOW_MARGIN)
# ---- v6 (print split, user: each piece separate): collar + 2 buttons = WHITE SLOTTED PIECES (like the boy: flat back, 0.15 gap, >= 0.8 deep, synth dome).
#      Neckline NZ(x) = gb_girl.py v5 bodice outline (keep in step). Collar 1.2..1.8 tall (was 0.95..1.55: too thin for 0.4), top 0.35 under the neckline.
NZ = lambda x: 1.6 + 2.0 * min(1.0, (x / 9.5) ** 2)
_xc = np.linspace(-9.0, 9.0, 73)
collar_g = Polygon([(x, NZ(x) - 0.35) for x in _xc] + [(x, NZ(x) - 1.85 - 0.3 * math.cos(2 * math.pi * x / 3.0)) for x in _xc[::-1]]).buffer(0.2, join_style=1).buffer(-0.2, join_style=1)
add("collar", "White", collar_g, dome="synth")
for k_, zb_ in ((1, -4.2), (2, -9.6)): add(f"button_{k_}", "White", Point(0, zb_).buffer(1.9, 64), dome="synth")
# ---- head icing arc first (v5.3): the bow is placed clear of it (user: bow up, not cutting into the icing) ----
ICE_W, ICE_AMP, ICE_WL, ICE_BOW_GAP, ICE_SAG, ICE_EYE = (1.6, 0.45, 4.0, 0.5, 3.5, 1.0) if ICE_MODE == "right" else (1.65, 0.45, 4.0, 0.05, 3.5, 1.0)   # v5.3 (user): lower, whole front, width ~half way to the limb strips (2.0)
eyes_keep = unary_union([poly(parts[n]["slot"]) for n in ("eye_L", "eye_R")])
def ice_arc(zm):                                   # symmetric arc, mid height zm, sag ICE_SAG over +-15, runs past both head edges (clipped below)
    R = (15 ** 2 + ICE_SAG ** 2) / (2 * ICE_SAG); cz = zm - R; aa = np.linspace(math.pi / 2 + 0.8, math.pi / 2 - 0.8, 800)
    rr = R + ICE_AMP * np.sin(2 * np.pi * (aa[0] - aa) * R / ICE_WL); return LineString(np.c_[rr * np.cos(aa), cz + rr * np.sin(aa)])
if ICE_MODE == "front":
    for zm in np.arange(20.0, 30.0, 0.25):         # lowest arc that keeps ICE_EYE from the eye slots
        ice_line = ice_arc(zm)
        if ice_line.buffer(ICE_W / 2 + GAP).distance(eyes_keep) >= ICE_EYE: break
bow0 = poly(BP["bow"]["piece"]); bc = bow0.centroid; bow1 = affinity.rotate(affinity.scale(bow0, BOW_S, BOW_S, origin=bc), BOW_ROT, origin=bc)
keep_off = unary_union([poly(BP[n]["slot"]) for n in ("eye_L", "eye_R")]).buffer(1.3)
ice_off = ice_line.buffer(ICE_W / 2 + 2 * GAP + ICE_BOW_GAP) if ICE_MODE == "front" else Polygon()   # front: bow placed clear of the icing
best = None
for cx in np.arange(-20, 0, 0.25):
    for cz in np.arange(25, 40, 0.25):
        g = affinity.translate(bow1, cx - bc.x, cz - bc.y)
        if head_front.contains(g) and not g.intersects(keep_off) and not g.intersects(ice_off):
            s = -cx + cz
            if best is None or s > best[0]: best = (s, cx, cz, g)
assert best, "bow does not fit"
_, bcx, bcz, bow = best
add("bow", "Red", bow, dome="boy_bow", bow_map=dict(src=[bc.x, bc.y], dst=[bcx, bcz], s=BOW_S, rot=BOW_ROT))

# ---- head icing v5.2 (user: icing on the head by the bow, like GirlWithDress.gif; FRONT only): wavy strip on an arc under the bow knot,
#      over the forehead, to the right edge of the front-facing head. Clipped to head_front (margin), bow slot + ICE_BOW_GAP cut out. ----
if ICE_MODE == "right":                            # v5.2 arc: under the bow knot -> over the forehead -> right head edge (clipped square at head_front)
    def circ3(p1, p2, p3):
        A_ = np.array([[2 * (p2[0] - p1[0]), 2 * (p2[1] - p1[1])], [2 * (p3[0] - p1[0]), 2 * (p3[1] - p1[1])]])
        b_ = np.array([p2[0] ** 2 - p1[0] ** 2 + p2[1] ** 2 - p1[1] ** 2, p3[0] ** 2 - p1[0] ** 2 + p3[1] ** 2 - p1[1] ** 2]); c_ = np.linalg.solve(A_, b_)
        return c_, float(np.hypot(*(np.array(p1) - c_)))
    ic, ir = circ3((bcx, bcz - 0.5), (3.0, 29.0), (16.0, 22.5))
    a0, a1 = math.atan2(bcz - 0.5 - ic[1], bcx - 15 - ic[0]), math.atan2(18.0 - ic[1], 22.0 - ic[0]); aa = np.linspace(a0, a1, 600)
    rr = ir + ICE_AMP * np.sin(2 * np.pi * (a0 - aa) * ir / ICE_WL); ice_line = LineString(np.c_[ic[0] + rr * np.cos(aa), ic[1] + rr * np.sin(aa)])
    ice = ice_line.buffer(ICE_W / 2, cap_style=1).intersection(head_front).difference(poly(parts["bow"]["slot"]).buffer(ICE_BOW_GAP))
else:
    ice = ice_line.intersection(head_front.buffer(-ICE_W / 2)).buffer(ICE_W / 2, cap_style=1).difference(poly(parts["bow"]["slot"]).buffer(ICE_BOW_GAP))   # round ends inside the front head
head_ice = []
for g in sorted(getattr(ice, "geoms", [ice]), key=lambda q: q.bounds[0]):
    if g.geom_type != "Polygon" or g.area < 5.0: continue                 # tiny stub left of the bow dropped
    g = g.buffer(0.2, join_style=1).buffer(-0.2, join_style=1)
    assert g.distance(eyes_keep) > 1.0, "head icing too close to an eye"
    head_ice.append(dict(piece=ring(g), slot=ring(g.buffer(GAP, join_style=1)), area=round(g.area, 2), size=[round(g.bounds[2] - g.bounds[0], 2), round(g.bounds[3] - g.bounds[1], 2)]))
print("head icing", ICE_MODE, "w", ICE_W, "pieces", [(h["size"], h["area"]) for h in head_ice], "eye clearance", round(ice.distance(eyes_keep), 2))

# ---- dress v4 (user 2026-12-14 ~23:50: like the sanitizer-holder girl, LAYERED, no black lines). Cuts as v2 (raw):
# neck z_n 4.5, arm faces |x| 19 (box bottom z_ap -17.3), legs top z_t -26; hem bottom >= -31.1 raw (leg icing top -32.1 + 0.6 proud).
import re
XA, ZN, ZAP, ZT = 19.0 * K, 4.5 * K, -17.3 * K, -26.0 * K          # print mm, mesh-centred
Z_HEM, HEM_A = -31.1 * K, 24.5                                    # print: lowest hem, skirt half-width at the hem
SVGD = "G:/gimp-mcp/Projects/SVG/GingerbreadGirl/Final/GingerbreadGirl/GingerbreadGirl_"
def svg_polys(col):
    txt = open(SVGD + col + ".svg").read(); out = []
    for dd in re.findall(r'<path[^>]* d="([^"]+)"', txt):
        tok = re.findall(r"[MCZ]|-?[\d.]+", dd); i = 0; subs = []; cur = None
        while i < len(tok):
            t = tok[i]
            if t == "M": cur = [(float(tok[i + 1]), float(tok[i + 2]))]; subs.append(cur); i += 3
            elif t == "C":
                i += 1
                while i < len(tok) and tok[i] not in "MCZ":
                    q = [np.array(cur[-1])] + [np.array((float(tok[i + 2 * k]), float(tok[i + 2 * k + 1]))) for k in range(3)]; i += 6
                    for u in np.linspace(0, 1, 7)[1:]: cur.append(tuple((1 - u) ** 3 * q[0] + 3 * (1 - u) ** 2 * u * q[1] + 3 * (1 - u) * u ** 2 * q[2] + u ** 3 * q[3]))
            else: i += 1
        g = Polygon(subs[0]).buffer(0)
        for h in subs[1:]: g = g.symmetric_difference(Polygon(h).buffer(0))
        out.append(g)
    return out
SR, SW = svg_polys("Red"), svg_polys("White")
A = dict(bodice=SR[5], skirt=SR[6], ruffle_lo=SR[7], collar=SW[5], button_1=SW[6], button_2=SW[7], ruffle=SW[8])   # ids from Work/holder_svg/svg_ids.png
S0 = unary_union(list(A.values())); S = S0.buffer(50).buffer(-50)          # closes the black-line gaps (art units, ~101 / mm)
U0 = (A["bodice"].bounds[0] + A["bodice"].bounds[2]) / 2; V_TOP = A["bodice"].bounds[1]; V_W = A["bodice"].bounds[3]; V_H = S.bounds[3]
SXB = (XA - 0.05) / ((A["bodice"].bounds[2] - A["bodice"].bounds[0]) / 2); SXH = HEM_A / ((S.bounds[2] - S.bounds[0]) / 2)
def fmap(g):                                                                 # art (u, v down) -> print (x, z up): bodice ~uniform, skirt squashed + x scale -> hem
    def f(u, v):
        if v <= V_W: z = ZN + (v - V_TOP) * (ZAP - ZN) / (V_W - V_TOP); sx = SXB
        else: t = (v - V_W) / (V_H - V_W); z = ZAP + t * (Z_HEM - ZAP); sx = SXH + (SXB - SXH) * (1 - t) ** 4
        return ((u - U0) * sx, z)
    from shapely.ops import transform
    import warnings; warnings.filterwarnings("ignore", category=DeprecationWarning)
    return transform(lambda u, v, z=None: tuple(zip(*[f(a, b) for a, b in zip(np.atleast_1d(u), np.atleast_1d(v))])), g.segmentize(15))
M = {n: fmap(g) for n, g in A.items()}; Sm = fmap(S)
body_rect = Polygon([(-XA, ZAP), (XA, ZAP), (XA, ZN), (-XA, ZN)])   # glue faces (neck, arms) always full
D = unary_union([Sm.intersection(Polygon([(-60, ZAP - 0.01), (60, ZAP - 0.01), (60, Z_HEM - 5), (-60, Z_HEM - 5)])), body_rect,
                 Sm.intersection(Polygon([(-XA + 0.05, ZAP - 0.02), (XA - 0.05, ZAP - 0.02), (XA - 0.05, ZN), (-XA + 0.05, ZN)]))]).buffer(0)
D = D.buffer(0.3, join_style=1).buffer(-0.3, join_style=1)
if D.geom_type != "Polygon": D = max(D.geoms, key=lambda q: q.area)
grooves = fmap(S.buffer(-12).difference(S0.buffer(4))).intersection(D.buffer(-0.4))       # art black lines inside the dress -> V grooves
grooves = [g for g in getattr(grooves, "geoms", [grooves]) if g.area > 0.05]
trim = {}
for n in ("collar", "button_1", "button_2", "ruffle"):
    g = M[n].intersection(D.buffer(-0.3))
    if g.geom_type != "Polygon": g = max(g.geoms, key=lambda q: q.area)
    trim[n] = dict(piece=ring(g), area=round(g.area, 2), size=[round(g.bounds[2] - g.bounds[0], 2), round(g.bounds[3] - g.bounds[1], 2)])
rlo = M["ruffle_lo"].intersection(D.buffer(-0.01)); rlo = max(getattr(rlo, "geoms", [rlo]), key=lambda q: q.area)
dress_j = dict(piece=ring(D), area=round(D.area, 2), size=[round(D.bounds[2] - D.bounds[0], 2), round(D.bounds[3] - D.bounds[1], 2)],
               cuts=dict(x_a=XA, z_n=ZN, hem_hi=round(max(c[1] for c in D.exterior.coords if c[1] < Z_HEM + 3 and abs(c[0]) < 18), 3) if False else Z_HEM + 2.5,
                         z_ap=ZAP, z_t=ZT, hem_lo=Z_HEM, y_front=-7.3 * K, y_back=9.3 * K),
               trim=trim, grooves=[ring(g) for g in grooves], recess=dict(ruffle_lo=ring(rlo)),
               map=dict(u0=U0, v_top=V_TOP, v_waist=V_W, v_hem=V_H, sx_bodice=SXB, sx_hem=SXH))
json.dump(dict(units="print mm (raw x 0.773), x = mesh x, z = mesh z", K=K, gap=GAP, parts=parts, erase=erase, dress=dress_j, head_icing=head_ice),
          open(OUT + "Work/gb_girl_shapes.json", "w"))
for n, p in parts.items(): print(f"{p['colour']:5s} {n:8s} size {p['size']} area {p['area']}")
print(f"bow centre {bcx:.2f} {bcz:.2f} (print, mesh-centred) scale {BOW_S} rot {BOW_ROT}")
print("dress size", dress_j["size"], "area", dress_j["area"], "| trim", {n: t["size"] for n, t in trim.items()}, "| grooves", len(dress_j["grooves"]), "| map", {k: round(v, 4) for k, v in dress_j["map"].items()})
