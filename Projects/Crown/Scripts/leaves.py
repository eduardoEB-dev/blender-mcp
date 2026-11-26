# Laurel leaves (L + R) as 3 stacked layers, each a separate gold part (run inside Blender after gold_band.py).
# Per user sketch on ref front view: Lower (light green) = small leaves low on frieze beside center ornament;
# Middle (dark green) = big leaves rising from front corner toward center; Top (turquoise) = full branch from
# back (berries by pin loops) climbing to tall fan at front corner. Each layer drapes over the band + layers
# below it (radial height map + glue gap) -> print separately, glue stacked. Leaves within a layer = overlapping
# shells (slicer merges). Exports STL/leaves_<n>_<Layer>_<side>.stl.
import bpy, bmesh, math, os
from mathutils import Vector

exec(open(r"G:\Blender\blender-mcp\Projects\Crown\Scripts\crown_lib.py", encoding="utf-8").read())
umap()
STL = r"G:\Blender\blender-mcp\Projects\Crown\STL"
BACK_U = 6.0                     # top layer branch starts this far (arc) before gold band end
GAP = 0.15                       # glue gap between stacked layers
DU = 0.4                         # height map cell (mm, u + z)
DIL = 2                          # height map dilation (cells) -> upper layer clears lower leaf edges
SMOOTH = 10                      # underside envelope smoothing passes (drapes over lower leaves w/o bumps)
FRONT_U = 80.0                   # stations front of this: lower leaves clamp to layer low_z (beads stay visible)
NS, NT = 28, 9                   # leaf grid (length, width)
T_MAX, T_MIN = 1.4, 0.5          # leaf thickness: center, edges/tip
CURL, TILT, BOW = 0.8, 0.3, 0.35 # tip curl outward (mm), edge lift (x half-width), upward bow (mm, subtle)
PETIOLE = 0.18                   # narrow stalk over first frac of leaf
FLARE = 0.25                     # outward lean above band top (mm per mm)
BERRY_R = 2.0
TWIG_W, TWIG_D = 1.3, 0.7       # twig ribbon (half-width, half-depth) along path: ties layer leaves into one piece
# layers bottom -> top. path = cubic Bezier (u, z) back -> front (None = gold band end); leaf pairs every sp
# along it, +/- ang off path; length table along path; term = terminal leaf length; tip_u = leaf tips stop here;
# floor = (u, z): stations front of u keep leaf tips above z (lower layer shows below, per sketch)
# extra = [((u, z) base, (u, z) tip)]: hand-placed leaves (base on twig); term_tip_u = terminal leaf tip limit
LAYERS = [
    dict(name="Lower", path=((63.0, 12.0), (49.0, 12.5), (37.0, 14.5), (27.0, 15.5)), sp=11.0, ang=30.0,
         len_t=(0.0, 1.0), len_l=(20.0, 21.0), low3=False, term=26.6, tip_u=5.0, term_tip_u=0.3, low_z=10.0, berries=False,
         extra=[((27.0, 16.3), (4.0, 20.3)),      # fills gap: tip over center vine top arch (user)
                ((29.0, 15.2), (4.0, 12.3)), ((41.0, 14.3), (16.0, 10.9))]),  # bottom of frieze: no gaps under (ref)
    dict(name="Middle", path=((80.0, 9.0), (60.0, 13.0), (42.0, 24.0), (27.0, 29.0)), sp=13.0, ang=34.0,
         len_t=(0.0, 0.5, 1.0), len_l=(20.0, 25.0, 22.0), low3=False, term=20.0, tip_u=6.0, low_z=8.5, berries=False,
         floor=(36.0, 21.0)),
    dict(name="Top", path=(None, (150.0, 6.0), (85.0, 30.0), (50.0, 30.0)), sp=15.0, ang=36.0,
         len_t=(0.0, 0.4, 0.75, 1.0), len_l=(15.0, 22.0, 28.0, 24.0), low3=False, term=24.0, tip_u=20.0,
         low_z=8.5, berries=True),
]
MIN_FRAC = 0.8                   # leaves clipped by tip_u below this frac of full length are dropped
LOW3_ANG, LOW3_L = 25.0, 0.8     # extra lower leaf per front station (low3 layers)

def clear(v):
    """Gold band relief height at z=v + glue gap (beads proud ~2.0, rails/scroll/top rail ~1.1-1.3)."""
    bead = min(1.0, max(0.0, min(v - 1.8, 8.9 - v) / 0.8))
    return 1.45 + 0.7 * bead + FLARE * max(0.0, v - ZTOP)

def lerp_tab(x, xs, ys):
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            f = (x - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + (ys[i + 1] - ys[i]) * f
    return ys[-1]

# ---- radial height map of everything already placed (band = clear(), lower layers = leaf tops) ----
U0, V0 = -10.0, -5.0
NU, NV = int((_cu[-1] + 25 - U0) / DU), int((70 - V0) / DU)
H = [[-1e9] * NV for _ in range(NU)]
HD = H

def dilate(g, k):
    a = [[max(col[max(0, j - k):j + k + 1]) for j in range(NV)] for col in g]
    return [[max(a[i2][j] for i2 in range(max(0, i - k), min(NU, i + k + 1))) for j in range(NV)] for i in range(NU)]

def under(u, v):
    """Underside radial r at (u, v): band clearance or dilated lower-layer top + glue gap."""
    i, j = int((u - U0) / DU), int((v - V0) / DU)
    h = HD[i][j] if 0 <= i < NU and 0 <= j < NV else -1e9
    return max(R1 + clear(v), h + GAP)

def raster(top):
    """Max-splat leaf top grid [(u, v, r)] into H (triangles, barycentric)."""
    for i in range(NS):
        for j in range(NT):
            q = (top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j])
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                (ua, va, ra), (ub, vb, rb), (uc, vc, rc) = t
                den = (vb - vc) * (ua - uc) + (uc - ub) * (va - vc)
                if abs(den) < 1e-9: continue
                for ci in range(int((min(ua, ub, uc) - U0) / DU), int((max(ua, ub, uc) - U0) / DU) + 2):
                    for cj in range(int((min(va, vb, vc) - V0) / DU), int((max(va, vb, vc) - V0) / DU) + 2):
                        if not (0 <= ci < NU and 0 <= cj < NV): continue
                        pu, pv = U0 + ci * DU, V0 + cj * DU
                        w1 = ((vb - vc) * (pu - uc) + (uc - ub) * (pv - vc)) / den
                        w2 = ((vc - va) * (pu - uc) + (ua - uc) * (pv - vc)) / den
                        w3 = 1 - w1 - w2
                        if min(w1, w2, w3) < -0.05: continue
                        r = w1 * ra + w2 * rb + w3 * rc
                        if r > H[ci][cj]: H[ci][cj] = r

def leaf(ub, vb, d, L, lift):
    """Lanceolate leaf, base (ub, vb), unit dir d in (u, z) (u toward center = -). Returns (bot, top) grids
    of (u, v, r); underside drapes over under() w/ smoothed upper envelope."""
    p = (-d[1], d[0]) if d[0] >= 0 else (d[1], -d[0])  # perpendicular w/ upward component -> leaves bow up
    wh = L / 4.4                                       # plump (ref)
    norm = (0.45 / 1.35) ** 0.45 * (0.9 / 1.35) ** 0.9
    uv, base, ssr, tr = [], [], [], []
    for i in range(NS + 1):
        ss = 0.02 + 0.975 * i / NS
        w = wh * ss ** 0.45 * (1 - ss) ** 0.9 / norm
        pe = min(1.0, ss / PETIOLE); w *= 0.25 + 0.75 * pe * pe * (3 - 2 * pe)
        row, brow = [], []
        for j in range(NT + 1):
            t = -1 + 2 * j / NT
            o = t * w + BOW * math.sin(math.pi * ss)
            u, v = ub + ss * L * d[0] + o * p[0], vb + ss * L * d[1] + o * p[1]
            row.append((u, v)); brow.append(under(u, v))
        uv.append(row); base.append(brow); ssr.append((ss, w))
    env = [r[:] for r in base]
    for _ in range(SMOOTH):                            # upper envelope: fill dips, never go below base
        env = [[max(base[i][j], sum(env[a][b] for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
                                    if 0 <= a <= NS and 0 <= b <= NT) /
                    sum(1 for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= a <= NS and 0 <= b <= NT))
                for j in range(NT + 1)] for i in range(NS + 1)]
    bot, top = [], []
    for i in range(NS + 1):
        ss, w = ssr[i]
        br, tr = [], []
        for j in range(NT + 1):
            t = -1 + 2 * j / NT
            u, v = uv[i][j]
            r = env[i][j] + CURL * ss * ss + lift * (t + 1) / 2 * w
            th = T_MIN + (T_MAX - T_MIN) * (1 - t * t) * math.sin(math.pi * min(ss, 0.999)) ** 0.4
            th -= 0.3 * math.exp(-(t / 0.18) ** 2) * math.sin(math.pi * ss)       # midrib groove
            br.append((u, v, r)); tr.append((u, v, r + max(th, T_MIN)))
        bot.append(br); top.append(tr)
    return bot, top

def path_pts(cfg, n=300):
    p0 = cfg["path"][0] or (_cu[-1] - BACK_U, 5.0)
    ctl = (p0,) + cfg["path"][1:]
    pts = [tuple((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * e
                 for a, b, c, e in zip(*ctl)) for t in [i / n for i in range(n + 1)]]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
    return pts, cum

def plan_layer(cfg):
    """Leaf grids (u, v, r) for one layer (side-independent) + berry spots."""
    pts, cum = path_pts(cfg)
    leaves = []
    k, a = 0, cfg["sp"] * 0.5
    while a < cum[-1]:
        i = min(range(len(cum)), key=lambda q: abs(cum[q] - a))
        i0, i1 = max(i - 2, 0), min(i + 2, len(pts) - 1)
        tx, tz = pts[i1][0] - pts[i0][0], pts[i1][1] - pts[i0][1]; tl = math.hypot(tx, tz)
        tx, tz = tx / tl, tz / tl
        L = lerp_tab(a / cum[-1], cfg["len_t"], cfg["len_l"])
        rows = [(1, cfg["ang"], 1.0), (-1, cfg["ang"], 1.0)]  # (sg, angle, length x): sg +1 = lower, -1 = upper
        if cfg["low3"] and pts[i][0] < FRONT_U: rows.append((1, cfg["ang"] + LOW3_ANG, LOW3_L))
        for sg, pa, lf in rows:
            ang = math.radians(pa) * sg * (1 if tx < 0 else -1)
            dx, dz = tx * math.cos(ang) - tz * math.sin(ang), tx * math.sin(ang) + tz * math.cos(ang)
            ub, vb = pts[i]
            Ls = L * lf
            zmin = 1.0 + Ls / 5.0                          # keep lower leaf (tip + edge) above band bottom
            if ub < FRONT_U: zmin = max(zmin, cfg["low_z"] + Ls / 6.0)
            if "floor" in cfg and ub < cfg["floor"][0]: zmin = max(zmin, cfg["floor"][1] + Ls / 8.0)
            if vb + Ls * dz < zmin: dz = (zmin - vb) / Ls; dx = -math.sqrt(max(0.0, 1 - dz * dz))
            Lk = min(Ls, (ub - cfg["tip_u"]) / max(-dx, 0.2))
            if Lk < MIN_FRAC * Ls: continue                # would be clipped small -> drop (user: no small leaves)
            leaves.append(leaf(ub, vb, (dx, dz), Lk, TILT * (1 if (k + (sg > 0)) % 2 else 0.4)))
        k += 1; a += cfg["sp"]
    ub, vb = pts[-1]                                       # terminal leaf at tip, along path
    tx, tz = pts[-1][0] - pts[-4][0], pts[-1][1] - pts[-4][1]; tl = math.hypot(tx, tz)
    leaves.append(leaf(ub, vb, (tx / tl, tz / tl), min(cfg["term"], (ub - cfg.get("term_tip_u", cfg["tip_u"])) / max(-tx / tl, 0.2)), TILT))
    for (ub_, vb_), (ut, vt) in cfg.get("extra", []):
        L = math.hypot(ut - ub_, vt - vb_)
        leaves.append(leaf(ub_, vb_, ((ut - ub_) / L, (vt - vb_) / L), L, TILT))
    a0 = 0.0 if cfg["berries"] else max(0.0, cfg["sp"] * 0.5 - 2.0)  # twig from berries / first station to tip
    twig = [(u, v, under(u, v) + TWIG_D) for (u, v), cu in zip(pts, cum) if cu >= a0][::-3][::-1]   # keeps exact tip point (terminal leaf base)
    for e in (1.0, 2.0, 3.0):                             # run twig into terminal leaf (joins short tip leaves)
        u, v = ub + e * tx / tl, vb + e * tz / tl; twig.append((u, v, under(u, v) + TWIG_D))
    berries = []
    if cfg["berries"]:
        ub, vb = pts[0]
        for du, dv, dr in ((0.5, 0.0, 0.0), (3.0, 2.4, 0.2), (-1.8, 2.6, 0.1)):   # clustered: touch twig + each other
            berries.append((ub + du, vb + dv, under(ub + du, vb + dv) + BERRY_R + dr))
    return leaves, twig, berries

def build(s, leaves, twig, berries):
    bm = bmesh.new()
    tube(bm, [surf(s * u, v, r) for u, v, r in twig], lambda i: oval_n(uphi(s * twig[i][0])),
         lambda i: (TWIG_W * min(1.0, 0.5 + (len(twig) - 1 - i) / 8), TWIG_D))
    for bot_, top_ in leaves:
        bot = [[bm.verts.new(surf(s * u, v, r)) for u, v, r in row] for row in bot_]
        top = [[bm.verts.new(surf(s * u, v, r)) for u, v, r in row] for row in top_]
        for i in range(NS):
            for j in range(NT):
                bm.faces.new((top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]))
                bm.faces.new((bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]))
        rij = [(0, j) for j in range(NT + 1)] + [(i, NT) for i in range(1, NS + 1)] + \
              [(NS, j) for j in range(NT - 1, -1, -1)] + [(i, 0) for i in range(NS - 1, 0, -1)]
        for k in range(len(rij)):
            (i0, j0), (i1, j1) = rij[k], rij[(k + 1) % len(rij)]
            bm.faces.new((top[i1][j1], top[i0][j0], bot[i0][j0], bot[i1][j1]))
    for u, v, r in berries:
        g = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=BERRY_R)
        for vt in g["verts"]: vt.co = surf(s * u, v, r) + vt.co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

c = coll("Crown")
for nm in ("GoldLeavesR", "GoldLeavesL"): wipe(nm)        # old single-piece branches
for f in ("leaves_R.stl", "leaves_L.stl"):
    if os.path.exists(os.path.join(STL, f)): os.remove(os.path.join(STL, f))
for n, cfg in enumerate(LAYERS, 1):
    leaves, twig, berries = plan_layer(cfg)
    for _, top in leaves: raster(top)
    for u, v, r in twig:                                  # twig top into height map
        for ci in range(int((u - TWIG_W - U0) / DU), int((u + TWIG_W - U0) / DU) + 2):
            for cj in range(int((v - TWIG_W - V0) / DU), int((v + TWIG_W - V0) / DU) + 2):
                if 0 <= ci < NU and 0 <= cj < NV: H[ci][cj] = max(H[ci][cj], r + TWIG_D)                     # next layers drape over this one
    HD = dilate(H, DIL)
    for s, sd in ((1, "R"), (-1, "L")):
        o = mesh_obj(f"GoldLeaf{n}{cfg['name']}{sd}", build(s, leaves, twig, berries), c)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.wm.stl_export(filepath=os.path.join(STL, f"leaves_{n}_{cfg['name']}_{sd}.stl"),
                              export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
        zs = [v.co.z for v in o.data.vertices]
        print(f"{o.name}: leaves {len(leaves)}  verts {len(o.data.vertices)}  z {min(zs):.1f}..{max(zs):.1f}")
