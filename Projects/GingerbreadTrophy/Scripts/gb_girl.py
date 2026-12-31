"""GIRL step 2 (headless Blender): girl body with glue slots + pieces + 2-colour dress, PRINT scale (raw x 0.773). Same frame/rules as gb_boy.py v6.
"C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_girl.py -- [out_root]
In : Work/gb_mesh.npz, Work/gb_girl_shapes.json (gb_girl_prep.py), Work/gb_boy_shapes.json (boy bow dome source), Work/gb_ice.json (icing = same as boy)
Out: STL/Girl/*.stl (assembled coords), Work/gb_girl_parts.npz, Work/gb_girl_report.json, Renders/2026-12-14_girl-dress/girl_*.png
Steps:
  1 ERASE old bumps not used by the girl (2 round eyes, neck bow, 2 buttons): front-sheet vertices inside boy slot + 0.3 pushed back onto
    S = quadratic fit on a 2 mm ring + Laplace re-fill of the residual (chest group bow + buttons re-filled together) -> body flush, smooth, no boolean.
  2 PIECES (flat back, tilted plane floor >= DEPTH deep, as boy v2): mouth = boy mouth (original dome, v6 parabolic flank);
    eyes = happy arc + lashes, synthetic round dome (EDGE at rim -> EYE_H); bow = boy bow dome heights mapped through bow_map (x BOW_HS).
  3 DRESS (user: follows the body): back B = clean front surface (front-facing hits only, holes Laplace-filled, smoothed) + DEPTH.
    Red shell B-T(d)..B, T = DRESS_T with a rounded front edge (DRESS_R). Body pocket = prism(dress + GAP) & HF(B + GAP) (glue film GAP).
    White trim (2-colour, same print): TRIM_IN into the red + TRIM_P proud, rounded edge. Red = shell - white (touching, no overlap).
  4 ICING: 8 strips, identical to boy (gb_ice.json). One union of all cutters, one Manifold boolean."""
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = (argv[0].rstrip("/\\") + "/") if argv else P
REND = OUT + "Renders/2026-12-14_girl-dress/"
DEPTH, EDGE, DIL, ICE_PROUD, STEP, SOLVER = 0.8, 0.3, 0.36, 0.6, 0.12, "MANIFOLD"
EYE_H, BOW_HS = 1.15, 0.8                          # happy-eye dome peak (proud), bow dome height scale (bow outline x 0.7)
DSTEP, OFF, ROUND, ROUND_J, WALL_MIN = 0.12, 1.0, 3.0, 1.0, 0.8   # v4 dress grid, slab past the body front/back, edge rounds, min wall round the leg cavity
GROOVE_D, RECESS = 0.4, 0.4                                       # art black lines -> grooves; lower ruffle set back
PEG_R = dict(Head=2.0, Arm=1.75, Legs=2.0); PEG_L = dict(Head=5.0, Arm=4.0, Legs=4.0); PEG_GAP, PEG_END, LEG_PEG_X = 0.15, 0.4, 7.7
TRIM_IN, TRIM_P, TRIM_R = 0.4, 0.8, 0.35            # white trim: into the red, proud of the red, edge roll
J = json.load(open(OUT + "Work/gb_girl_shapes.json")); K = J["K"]; GAP = J["gap"]; PARTS = J["parts"]; DR = J["dress"]
BOY = json.load(open(OUT + "Work/gb_boy_shapes.json"))["parts"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
d = np.load(OUT + "Work/gb_mesh.npz"); V = d["v"] * K; ZOFF = float(-V[:, 2].min()); V[:, 2] += ZOFF
def link(name, me):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def mesh_obj(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist()); me.validate(); me.update(); return link(name, me)
def from_bm(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me)
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return v, nm
def boolean(o, other, op):
    m = o.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = other; m.solver = SOLVER
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="b"); return o
def dup(o, name):
    t = o.copy(); t.data = o.data.copy(); t.name = name; sc.collection.objects.link(t); return t
body = mesh_obj("Girl_Body", V, d["f"])
if stats(body)[0] < 0:
    bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(body.data); bm.free()
v0, nm0 = stats(body); print("body volume", round(v0, 1), "nonmanifold", nm0)
tree = None
def build_tree():
    global tree; tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
build_tree()
def front_hit(x, z):
    h = tree.ray_cast(Vector((x, -60.0, z)), Vector((0, 1, 0)), 200.0); return h
def zc(r): return [(x, z + ZOFF) for x, z in r]
def prism(name, ring, y0, y1):
    bm = bmesh.new(); r = zc(ring)
    a = [bm.verts.new((x, y0, z)) for x, z in r]; b = [bm.verts.new((x, y1, z)) for x, z in r]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    return from_bm(name, bm)
def prism_plane(name, ring, y0, fn):
    bm = bmesh.new(); r = zc(ring)
    a = [bm.verts.new((x, y0, z)) for x, z in r]; b = [bm.verts.new((x, fn(x, z), z)) for x, z in r]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    return from_bm(name, bm)
def nd_dilate(m, k):
    for _ in range(k):
        mp = np.pad(m, 1); m = m | mp[:-2, 1:-1] | mp[2:, 1:-1] | mp[1:-1, :-2] | mp[1:-1, 2:]
    return m
def nd_erode(m, k): return ~nd_dilate(~m, k)
def parab_dilate(h, R):
    o = np.arange(h.shape[1]) * STEP; Dx = (o[:, None] - o[None]) ** 2 / (2 * R)
    a = (h[:, None, :] - Dx[None]).max(2)
    o = np.arange(h.shape[0]) * STEP; Dz = (o[:, None] - o[None]) ** 2 / (2 * R)
    return (a.T[:, None, :] - Dz[None]).max(2).T
def inside_mask(ring, xs, zs):
    r = np.array(zc(ring)); X, Z = np.meshgrid(xs, zs); res = np.zeros(X.shape, bool)
    for (xa, za), (xb, zb) in zip(r, np.roll(r, -1, 0)):
        res ^= ((za > Z) != (zb > Z)) & (X < (xb - xa) * (Z - za) / (zb - za + 1e-12) + xa)
    return res
def edge_dist(ring, xs, zs, skip_below=None):      # distance of each grid cell to the outline (mm); segments wholly below skip_below ignored
    r = np.array(zc(ring)); X, Z = np.meshgrid(xs, zs); p = np.c_[X.ravel(), Z.ravel()]; seg = r; dv = np.roll(r, -1, 0) - r
    if skip_below is not None:
        k_ = ~((r[:, 1] < skip_below) & (np.roll(r, -1, 0)[:, 1] < skip_below)); seg, dv = seg[k_], dv[k_]
    L2 = (dv ** 2).sum(1) + 1e-12; out = np.full(len(p), 1e9)
    for k in range(0, len(p), 20000):
        q = p[k:k + 20000]; t = np.clip(((q[:, None] - seg[None]) * dv[None]).sum(2) / L2[None], 0, 1)
        out[k:k + 20000] = np.linalg.norm(q[:, None] - (seg[None] + t[..., None] * dv[None]), axis=2).min(1)
    return out.reshape(X.shape)
def surface_grid(rings, margin=1.0, step=STEP, normals=False):
    r = np.vstack([np.array(zc(q)) for q in rings]); x0, z0 = r.min(0) - margin; x1, z1 = r.max(0) + margin
    xs = np.arange(x0, x1 + step, step); zs = np.arange(z0, z1 + step, step)
    Y = np.full((len(zs), len(xs)), np.nan); NY = np.zeros(Y.shape)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            h = front_hit(x, z)
            if h[0] is not None: Y[i, j] = h[0].y; NY[i, j] = h[1].y
    hit = ~np.isnan(Y)
    while np.isnan(Y).any():
        Yp = np.pad(Y, 1, constant_values=np.nan); nb = np.stack([Yp[:-2, 1:-1], Yp[2:, 1:-1], Yp[1:-1, :-2], Yp[1:-1, 2:]])
        fill = np.isnan(Y) & (~np.isnan(nb)).any(0)
        if not fill.any(): Y[np.isnan(Y)] = 0.0; break
        Y[fill] = np.nanmax(nb, axis=0)[fill]
    return (xs, zs, Y, hit, NY) if normals else (xs, zs, Y, hit)
def laplace(S, m, iters=3000):
    S = S.copy()
    for _ in range(iters):
        Sp = np.pad(S, 1, mode="edge"); S[m] = ((Sp[:-2, 1:-1] + Sp[2:, 1:-1] + Sp[1:-1, :-2] + Sp[1:-1, 2:]) / 4)[m]
    return S
def smooth_surface(grid, rings, iters=3000):
    xs, zs, Y, hit = grid[:4]; m = np.zeros(Y.shape, bool)
    for q in rings: m |= inside_mask(q, xs, zs)
    return xs, zs, laplace(Y, m, iters), hit
def smooth_surface_q(grid, rings, ring_mm=2.0, iters=3000):   # erase fill that keeps curvature: quadratic fit on the ring + Laplace of the residual
    xs, zs, Y, hit = grid[:4]; m = np.zeros(Y.shape, bool)
    for q in rings: m |= inside_mask(q, xs, zs)
    an = nd_dilate(m, int(round(ring_mm / (xs[1] - xs[0])))) & ~m & hit; X, Z = np.meshgrid(xs, zs)
    A = lambda x, z: np.c_[np.ones(x.size), x.ravel(), z.ravel(), x.ravel() ** 2, z.ravel() ** 2, x.ravel() * z.ravel()]
    k = np.linalg.lstsq(A(X[an], Z[an]), Y[an], rcond=None)[0]; fit = (A(X, Z) @ k).reshape(Y.shape)
    return xs, zs, fit + laplace(Y - fit, m, iters), hit
CH_STEP, CH_DIL = 0.2, 2.0                          # chest erase grid (mm), outline grown by CH_DIL before the fill
def biharm_fill(grid, rings, dil, tol=1e-7, maxit=20000):   # Rebuild-Jagged-Surfaces method: biharmonic height field anchored to the clean surface
    xs, zs, Y, hit = grid[:4]; st = xs[1] - xs[0]; m = np.zeros(Y.shape, bool)
    for q in rings: m |= inside_mask(q, xs, zs)
    m = nd_dilate(m, int(round(dil / st))) & nd_erode(hit, 3); m[:3] = m[-3:] = False; m[:, :3] = m[:, -3:] = False
    def L(u):
        up = np.pad(u, 1); return up[:-2, 1:-1] + up[2:, 1:-1] + up[1:-1, :-2] + up[1:-1, 2:] - 4 * u
    def A(x):
        X = np.zeros(Y.shape); X[m] = x; return L(L(X))[m]
    u0 = smooth_surface_q(grid, rings)[2].copy(); u0[~m] = Y[~m]           # start = old fill (fast), fixed outside m
    b = -L(L(u0))[m]; x = np.zeros(int(m.sum())); r = b.copy(); p_ = r.copy(); rr = r @ r; b0 = np.sqrt(b @ b) + 1e-30
    for it in range(maxit):
        Ap = A(p_); a = rr / (p_ @ Ap); x += a * p_; r -= a * Ap; rn = r @ r
        if np.sqrt(rn) / b0 < tol: break
        p_ = r + (rn / rr) * p_; rr = rn
    S = u0.copy(); S[m] += x; print("biharm fill cells", int(m.sum()), "iters", it + 1, "max change vs old fill", round(float(np.abs(x).max()), 3))
    return xs, zs, S, hit
def hf_block(name, grid, dy, ymax):
    xs, zs, Y = grid[:3]; top = np.minimum(Y + dy, ymax); nz, nx = top.shape; bm = bmesh.new()
    T = [[bm.verts.new((xs[j], top[i, j], zs[i])) for j in range(nx)] for i in range(nz)]
    B = [[bm.verts.new((xs[j], -60.0, zs[i])) for j in range(nx)] for i in range(nz)]
    for i in range(nz - 1):
        for j in range(nx - 1):
            bm.faces.new((T[i][j], T[i][j + 1], T[i + 1][j + 1], T[i + 1][j])); bm.faces.new((B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]))
    edge = [(0, j) for j in range(nx)] + [(i, nx - 1) for i in range(1, nz)] + [(nz - 1, j) for j in range(nx - 2, -1, -1)] + [(i, 0) for i in range(nz - 2, 0, -1)]
    for k in range(len(edge)):
        (a, b), (c, e) = edge[k], edge[(k + 1) % len(edge)]; bm.faces.new((T[a][b], B[a][b], B[c][e], T[c][e]))
    return from_bm(name, bm)
def bilinear(xs, zs, H, x, z):
    fx = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001); fz = np.clip((z - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001)
    j = np.floor(fx).astype(int); i = np.floor(fz).astype(int); wx = fx - j; wz = fz - i
    out = H[i, j] * (1 - wx) * (1 - wz) + H[i, j + 1] * wx * (1 - wz) + H[i + 1, j] * (1 - wx) * wz + H[i + 1, j + 1] * wx * wz
    outside = (x < xs[0]) | (x > xs[-1]) | (z < zs[0]) | (z > zs[-1]); return np.where(outside, 0.0, out)
def clean_mesh(pc):
    bm = bmesh.new(); bm.from_mesh(pc.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
    be = [e for e in bm.edges if e.is_boundary]
    if be: bmesh.ops.holes_fill(bm, edges=be, sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    e4 = [e for e in bm.edges if len(e.link_faces) == 4]
    if e4: bmesh.ops.split_edges(bm, edges=e4)
    bm.to_mesh(pc.data); bm.free()
def dilate_disk(hb, k):
    hd = hb.copy(); hp = np.pad(hb, k, mode="edge"); nz, nx = hb.shape
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            if di * di + dj * dj <= k * k: hd = np.maximum(hd, hp[k + di:k + di + nz, k + dj:k + dj + nx])
    return hd

# ---- boy bow dome (heights over the smooth chest, v5 DIL growth) on the ORIGINAL body: source for the girl bow ----
gb = surface_grid([BOY["bow"]["slot"]], margin=2.0); sb = smooth_surface(gb, [BOY["bow"]["slot"]])
BOWH = (sb[0], sb[1], dilate_disk(np.clip(sb[2] - gb[2], 0, None), int(round(DIL / STEP)))); print("boy bow dome max", round(float(BOWH[2].max()), 2))
rep = {}; groups = [["eye_L"], ["eye_R"], ["mouth"], ["bow", "button_top", "button_bot"]]

# ---- 1 ERASE (vertex displacement, no boolean: no seam ring) ----
erased = 0
for gi, names in enumerate(groups):
    rings = [J["erase"][n] for n in names]
    if "bow" in names or "mouth" in names:              # v5.1 (user: bow ghost under the collar): biharmonic fill, slope continuous at the edge
        g0 = surface_grid(rings, margin=5.0, step=CH_STEP); g = biharm_fill(g0, rings, CH_DIL)
    else:
        g0 = surface_grid(rings, margin=3.0); g = smooth_surface_q(g0, rings)
    xs, zs, S = g[:3]; hb = (S - g0[2])[g0[3]]; Vb = np.array([v.co[:] for v in body.data.vertices])
    s_at = bilinear(xs, zs, S, Vb[:, 0], Vb[:, 2]); m = np.zeros(len(Vb), bool)
    inb = (Vb[:, 0] > xs[0]) & (Vb[:, 0] < xs[-1]) & (Vb[:, 2] > zs[0]) & (Vb[:, 2] < zs[-1])
    mg = np.zeros(S.shape, bool)
    for q in rings: mg |= inside_mask(q, xs, zs)
    mg = nd_dilate(mg, int(round((CH_DIL + 0.6) / (xs[1] - xs[0]))) if ("bow" in names or "mouth" in names) else 8)                                                   # region + ~1 mm only (not the whole grid rectangle)
    ci = np.clip(np.rint((Vb[:, 2] - zs[0]) / (zs[1] - zs[0])).astype(int), 0, len(zs) - 1); cj = np.clip(np.rint((Vb[:, 0] - xs[0]) / (xs[1] - xs[0])).astype(int), 0, len(xs) - 1)
    inb &= mg[ci, cj]
    m[inb] = (Vb[inb, 1] < s_at[inb] + 1.0) & (Vb[inb, 1] > s_at[inb] - 4.0)  # front sheet: bumps shaved AND the groove round the old eye filled
    Vb[m, 1] = s_at[m]; body.data.vertices.foreach_set("co", Vb.ravel()); body.data.update(); erased += int(m.sum())
    rep["erase_" + "+".join(names)] = dict(bump_max=round(float(hb.max()), 2), verts=int(m.sum()))
    print("erase", names, "bump max", round(float(hb.max()), 2), "verts moved", int(m.sum()))
    build_tree()
ve, nme = stats(body); print("erased", round(v0 - ve, 1), "mm3 nonmanifold", nme); rep["erased_mm3"] = round(v0 - ve, 1)

# ---- 2 PIECES ----
cutters, pieces = [], {}
for name, p in PARTS.items():
    g0 = surface_grid([p["slot"]], margin=2.0); g = smooth_surface(g0, [p["slot"]]); xs, zs, Y, hit = g
    mk = inside_mask(p["piece"], xs, zs); XX, ZZ = np.meshgrid(xs, zs)
    A = np.c_[XX[mk], ZZ[mk], np.ones(mk.sum())]; pa, pb, pc0 = np.linalg.lstsq(A, Y[mk], rcond=None)[0]
    C = pc0 + float((Y[mk] - A @ np.array([pa, pb, pc0])).max()) + DEPTH
    fl = lambda x, z, d=0.0, pa=pa, pb=pb, C=C: pa * x + pb * z + C + d; dep = fl(XX[mk], ZZ[mk]) - Y[mk]
    cutters.append(prism_plane("cut_" + name, p["slot"], -59.0, fl)); ytop = float(dep.max() + Y[mk].max()) + 5
    pm = mk; rim = pm & ~nd_erode(pm, 1); Rp = 0.0
    if p["dome"] == "orig":                         # = boy v5/v6 (mouth)
        hb = np.clip(Y - g0[2], 0, None); hd = dilate_disk(hb, int(round(DIL / STEP)))
        if hd[rim].min() < EDGE - 1e-3:
            lo_r, hi_r = 0.05, 200.0
            for _ in range(30):
                Rp = (lo_r * hi_r) ** 0.5
                if parab_dilate(hb, Rp)[rim].min() >= EDGE: hi_r = Rp
                else: lo_r = Rp
            Rp = hi_r; hd = np.maximum(hd, parab_dilate(hb, Rp))
    elif p["dome"] == "synth":                      # round band dome: EDGE at the outline -> EYE_H on the centreline
        dd = edge_dist(p["piece"], xs, zs); w = float(dd[pm].max()); u = np.clip(dd / w, 0, 1)
        hd = EDGE + (EYE_H - EDGE) * np.sqrt(1 - (1 - u) ** 2)
    else:                                           # boy bow dome through the similarity (girl -> boy coords)
        bm_ = p["bow_map"]; s, th = bm_["s"], math.radians(bm_["rot"]); src = np.array(bm_["src"]); dst = np.array(bm_["dst"])
        qx, qz = XX - (dst[0]), ZZ - ZOFF - dst[1]; c_, s_ = math.cos(-th), math.sin(-th)
        bx = (c_ * qx - s_ * qz) / s + src[0]; bz = (s_ * qx + c_ * qz) / s + src[1] + ZOFF
        hd = BOW_HS * bilinear(BOWH[0], BOWH[1], BOWH[2], bx, bz)
    proud = np.where(pm, np.maximum(hd, EDGE), EDGE)
    top = hf_block("top_" + name, (xs, zs, Y - proud), 0.0, ytop)
    pc = prism_plane(name, p["piece"], -59.0, fl); boolean(pc, top, "DIFFERENCE"); bpy.data.objects.remove(top); clean_mesh(pc)
    pc.name = f"Girl_{p['colour']}_{name}"; pieces[name] = pc; vv, nm = stats(pc)
    rep[name] = dict(colour=p["colour"], kind="flat", plane=[float(pa), float(pb), float(C)], depth=[round(float(dep.min()), 2), round(float(dep.max()), 2)],
                     dome=p["dome"], dome_R=round(Rp, 2), proud_max=round(float(proud[pm].max()), 2), volume=round(vv, 3), nonmanifold=nm, size=[round(x, 2) for x in pc.dimensions])
    print(f"{p['colour']:5s} {name:8s} vol {vv:8.3f} nm {nm} size {rep[name]['size']} depth {rep[name]['depth']} proud_max {rep[name]['proud_max']}")

# ---- 3b HEAD ICING v5.2 (user: icing on the head by the bow, FRONT only): groove = slot prism down to the surface + DEPTH (follows the head),
#      white strip DEPTH - 0.03 in + ICE_PROUD proud (rounded edge), like the limb strips. Cutters join the one union below. ----
for k, q in enumerate(J.get("head_icing", [])):
    name = f"icing_head_{k + 1}"; g0 = surface_grid([q["slot"]], margin=2.0); xs, zs, Y = g0[:3]
    c = prism("cut_" + name, q["slot"], -59.0, 59.0); h_ = hf_block("h", (xs, zs, Y + DEPTH), 0.0, 59.0); boolean(c, h_, "INTERSECT"); bpy.data.objects.remove(h_); cutters.append(c)
    td = edge_dist(q["piece"], xs, zs); pr = ICE_PROUD * np.clip(0.55 + 0.45 * td / 0.5, 0, 1)
    w = prism(name, q["piece"], -59.0, 59.0); h_ = hf_block("h", (xs, zs, Y + DEPTH - 0.03), 0.0, 59.0); boolean(w, h_, "INTERSECT"); bpy.data.objects.remove(h_)
    h_ = hf_block("h", (xs, zs, Y - pr), 0.0, 59.0); boolean(w, h_, "DIFFERENCE"); bpy.data.objects.remove(h_); clean_mesh(w)
    w.name = f"Girl_White_{name}"; pieces[name] = w; vv, nm = stats(w)
    rep[name] = dict(colour="White", kind="head_ice", insert="+y", volume=round(vv, 3), nonmanifold=nm, size=[round(x, 2) for x in w.dimensions]); print("White", name, "vol", round(vv, 3), "nm", nm, "size", rep[name]["size"])

# ---- 4 ICING (as boy) ----
ICE = json.load(open(OUT + "Work/gb_ice.json"))
def band_solid(name, ring, L, lo_d, hi_fn):
    bm = bmesh.new(); vs = [bm.verts.new((u, t, 0.0)) for u, t in ring]; f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="BEAUTY")
    for _ in range(8):
        long = [e for e in bm.edges if e.calc_length() > 0.6]
        if not long: break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update(); V2 = np.array([v.co[:2] for v in bm.verts]); F2 = np.array([[v.index for v in fa.verts] for fa in bm.faces]); bm.free()
    a = V2[F2]; ccw = ((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])) > 0
    F2[~ccw] = F2[~ccw][:, ::-1]
    S = np.array(L["S"]); N, M = S.shape; ts0, dt = L["ts"][0], L["ts"][1] - L["ts"][0]
    th = V2[:, 0] / L["rm"]; fi = ((th - L["th0"]) / L["dth"]) % N; fj = np.clip((V2[:, 1] - ts0) / dt, 0, M - 1.001)
    i0 = np.floor(fi).astype(int) % N; j0 = np.floor(fj).astype(int); wi = fi - np.floor(fi); wj = fj - j0; i1 = (i0 + 1) % N
    s = S[i0, j0] * (1 - wi) * (1 - wj) + S[i1, j0] * wi * (1 - wj) + S[i0, j0 + 1] * (1 - wi) * wj + S[i1, j0 + 1] * wi * wj
    seg = np.array(ring); dvec = np.roll(seg, -1, 0) - seg; L2 = (dvec ** 2).sum(1) + 1e-12
    tt = np.clip((((V2[:, None, :] - seg[None]) * dvec[None]).sum(2)) / L2[None], 0, 1)
    dist = np.linalg.norm(V2[:, None, :] - (seg[None] + tt[..., None] * dvec[None]), axis=2).min(1)
    lo, hi = s + lo_d, s + hi_fn(dist)
    c0, dd_, e1, e2 = (np.array(L[k]) for k in ("c0", "d", "e1", "e2"))
    rad = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2; base = c0 + V2[:, 1:2] * dd_
    n = len(V2); e = np.r_[F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]
    _, inv, cnt = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); bd = e[cnt[inv.ravel()] == 1]
    faces = [list(f) for f in F2[:, ::-1]] + [list(f + n) for f in F2] + [[a_, b_, b_ + n] for a_, b_ in bd] + [[a_, b_ + n, a_ + n] for a_, b_ in bd]
    o = mesh_obj(name, np.r_[base + lo[:, None] * rad, base + hi[:, None] * rad], faces)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    if stats(o)[0] < 0:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    return o
for limb, L in ICE.items():
    for q in L["pieces"]:
        name = q["name"]; cutters.append(band_solid("cut_" + name, q["slot"], L, -DEPTH, lambda dd: np.full_like(dd, 1.5)))
        pc = band_solid(name, q["piece"], L, -DEPTH + 0.03, lambda dd: ICE_PROUD * np.clip(0.55 + 0.45 * dd / 0.5, 0, 1))
        pc.name = f"Girl_White_{name}"; pieces[name] = pc; vv, nm = stats(pc)
        rep[name] = dict(colour="White", kind="ice", limb=limb, side=q["side"], insert=q["insert"], volume=round(vv, 3), nonmanifold=nm, size=[round(x, 2) for x in pc.dimensions])
for c in cutters[1:]:
    boolean(cutters[0], c, "UNION"); bpy.data.objects.remove(c)
boolean(body, cutters[0], "DIFFERENCE"); bpy.data.objects.remove(cutters[0])
def fix_edges(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); e4 = [e for e in bm.edges if len(e.link_faces) > 2]
    if e4: bmesh.ops.split_edges(bm, edges=e4)
    bm.to_mesh(o.data); bm.free(); return len(e4)
fix_edges(body); vb, nmb = stats(body); rep["body_slotted"] = dict(volume=round(vb, 1), nonmanifold=nmb)
print("BODY slotted vol", round(vb, 1), "nonmanifold", nmb)

# ---- 5 DRESS v5 (user 2026-12-15: ORIGINAL torso turned red up to the waist + fluffy skirt from the waist, no box/slab).
#      Body stays ONE shape. Red bodice = body inside a front-view outline (scoop neckline, curved armholes, through the whole depth).
#      Skirt = ruffled bell from the waist (13 folds, wavy hem), solid near the waist, shell lower down; white hem band (+0.3 proud),
#      white scalloped collar + 2 buttons raised on the bodice. Parts touch (no overlap) -> one multi-colour print or glued, decided later ----
build_tree()
NZ = lambda x: 1.6 + 2.0 * min(1.0, (x / 9.5) ** 2)                           # neckline height (mesh-centred print z)
NECK = [(-13.6, 3.6)] + [(x, NZ(x)) for x in np.linspace(-9.5, 9.5, 39)] + [(13.6, 3.6)]
ARM = [(12.4, 1.5), (11.8, -1.5), (11.6, -4.5), (11.9, -7.5), (12.7, -10.2), (13.9, -12.4), (15.5, -13.8), (20.5, -14.3), (20.5, -17.5)]
BOD = NECK + ARM + [(-x, z) for x, z in ARM[::-1]]
bod = prism("bodice_cut", BOD, -59.0, 59.0)
ZW, ZH, HW = -14.8, -23.3, 0.45                                                 # skirt top (waist), mean hem, hem wave
AW, BW, AH, BH, YCS = 14.3, 5.9, 23.5, 10.8, 0.75                                # section half-axes waist (inside the bodice: no ledge) / hem, centre y
NF, AMP, TH, TB, WP = 13, 0.055, 1.6, 0.76, 0.3                                  # folds, fold amp (x radius), shell, white band from t, white proud
M = 416; th = np.linspace(0, 2 * np.pi, M, endpoint=False); cs, sn = np.cos(th), np.sin(th)
def sect(a, b, n): return np.c_[a * np.sign(cs) * np.abs(cs) ** (2 / n), b * np.sign(sn) * np.abs(sn) ** (2 / n)]
P_ = sect(AH, BH, 2.3); sl = np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1); s_ = np.r_[0, np.cumsum(sl)[:-1]] / sl.sum()
fold = np.cos(2 * np.pi * NF * s_)
def outer(t, extra=0.0):
    f = 1 - (1 - t) ** 2.2; p = sect(AW + (AH - AW) * f, BW + (BH - BW) * f, 2.8 - 0.5 * t) * (1 + AMP * t ** 0.7 * fold)[:, None]
    if extra: p = p + extra * p / np.linalg.norm(p, axis=1)[:, None]
    return p, ZW + (ZH - HW * fold - ZW) * t
def inner(t):
    g = t ** 1.6; p = sect(AW - 2.2 + (AH - TH - AW + 2.2) * g, BW - 2.2 + (BH - TH - BW + 2.2) * g, 2.8 - 0.5 * t) * (1 + AMP * t ** 0.7 * fold)[:, None]
    return p, ZW + (ZH - HW * fold - ZW) * t
def lip(po, pi, z, k=6):
    mid, dd = (po + pi) / 2, (po - pi) / 2; r = np.linalg.norm(dd, axis=1)
    return [(mid + dd * math.cos(math.pi * i / k), z - r * math.sin(math.pi * i / k)) for i in range(1, k)]
def tube(name, rows):
    Vt = np.vstack([np.c_[p[:, 0], p[:, 1] + YCS, z + ZOFF] for p, z in rows]); R = len(rows); F = []
    for r in range(R):
        for i in range(M):
            a, b = r * M + i, r * M + (i + 1) % M; c, d = ((r + 1) % R) * M + (i + 1) % M, ((r + 1) % R) * M + i; F.append((a, b, c, d))
    o = mesh_obj(name, Vt, F); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    if stats(o)[0] < 0:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    return o
tr = np.linspace(0, TB, 34); tw = np.linspace(TB, 1, 12)
red_sk = tube("skirt_red", [outer(t) for t in tr] + [inner(t) for t in tr[::-1]])
po, zo = outer(1.0, WP); pi_, _ = inner(1.0)
white_sk = tube("Girl_DressWhite_hem", [outer(t, WP) for t in tw] + lip(po, pi_, zo) + [inner(t) for t in tw[::-1]])
# split: red = body in the bodice outline + red skirt - white trim; brown = body - bodice - skirt
dress = dup(body, "Girl_Red_dress"); boolean(dress, bod, "INTERSECT")
boolean(body, bod, "DIFFERENCE"); bpy.data.objects.remove(bod)
boolean(body, red_sk, "DIFFERENCE"); boolean(body, white_sk, "DIFFERENCE")
print("nm red_sk", stats(red_sk), "white_sk", stats(white_sk), "bodice", stats(dress))
boolean(dress, red_sk, "UNION"); bpy.data.objects.remove(red_sk); print("nm +skirt", stats(dress))
boolean(dress, white_sk, "DIFFERENCE")
def final_clean(o):                                                   # no clean_mesh merge (broke v4 dress): triangulate, drop slivers, split >2-face edges
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
    e4 = [e for e in bm.edges if len(e.link_faces) > 2]
    if e4: bmesh.ops.split_edges(bm, edges=e4)
    be = [e for e in bm.edges if e.is_boundary]
    if be: bmesh.ops.holes_fill(bm, edges=be, sides=0)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
fix_edges(dress); fix_edges(body)
# ---- 6 PRINT SPLIT v6 (user 2026-12-15: "same as the boy, each piece separate"): brown body falls apart at the dress into 4 islands
#      (head, arm_L, arm_R, legs) -> separate prints; collar + buttons are now slotted pieces (step 2, prep parts); hem = separate white ring.
#      Pegs (glue + alignment, everything prints in assembled orientation): dress -> UP into the head (head bottom stays clean);
#      arms -> sideways into the dress; legs -> 2 UP into the dress. Holes = peg + PEG_GAP radial, + PEG_END deeper. ----
def cyl(name, p0, p1, r, seg=48):
    p0, p1 = Vector(p0), Vector(p1); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=(p1 - p0).length); o = from_bm(name, bm)
    q = (p1 - p0).to_track_quat("Z", "Y"); o.data.transform(Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()); return o
def drop_specks(o, min_v=200):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []
    for v in bm.verts:
        if v.index in seen: continue
        comp = {v}; st = [v]
        while st:
            a = st.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in comp: comp.add(b); st.append(b)
        seen |= {q.index for q in comp}
        if len(comp) < min_v: kill += list(comp)
    if kill: bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(o.data); bm.free(); return len(kill)
print("dress specks removed (verts)", drop_specks(dress))
for o in bpy.context.selected_objects: o.select_set(False)
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
isl = [o for o in bpy.context.selected_objects if o.type == "MESH"]; print("brown islands", len(isl))
assert len(isl) == 4, [o.name for o in isl]
bc_ = {o: np.array([v.co[:] for v in o.data.vertices]).mean(0) for o in isl}
order = sorted(isl, key=lambda o: bc_[o][2]); legs_o, head_o = order[0], order[-1]; arms = sorted(order[1:3], key=lambda o: bc_[o][0])
parts = {"Legs": legs_o, "Arm_L": arms[0], "Arm_R": arms[1], "Head": head_o}
for k, o in parts.items(): o.name = "Girl_" + k
YC = 0.75; NZ0 = NZ(0.0) + ZOFF; Z_ARM = -4.5 + ZOFF; XA_ = 11.6; ZB = -17.5 + ZOFF        # neckline at x 0, arm peg height + armhole x there, bodice bottom
PEGS = [("dress", "Head", (0, YC, NZ0 - 1.5), (0, YC, NZ0 + PEG_L["Head"]), PEG_R["Head"]),
        ("Arm_L", "dress", (-XA_ - 1.5, YC, Z_ARM), (-XA_ + PEG_L["Arm"], YC, Z_ARM), PEG_R["Arm"]),
        ("Arm_R", "dress", (XA_ + 1.5, YC, Z_ARM), (XA_ - PEG_L["Arm"], YC, Z_ARM), PEG_R["Arm"])] + \
       [("Legs", "dress", (sx * LEG_PEG_X, YC, ZB - 1.5), (sx * LEG_PEG_X, YC, ZB + PEG_L["Legs"]), PEG_R["Legs"]) for sx in (-1, 1)]
allp0 = dict(parts, dress=dress); pre = {k: dup(o, "pre_" + k) for k, o in allp0.items()}
walls = {}
for src, dst, p0, p1, r in PEGS:
    p0v, p1v = Vector(p0), Vector(p1); dv = (p1v - p0v).normalized()
    c = cyl("peg", p0v, p1v, r); boolean(allp0[src], c, "UNION"); bpy.data.objects.remove(c)
    h = cyl("hole", p0v, p1v + dv * PEG_END, r + PEG_GAP); boolean(allp0[dst], h, "DIFFERENCE"); bpy.data.objects.remove(h)
    wc = cyl("wall", p0v + dv * 2.5, p1v + dv * (PEG_END + WALL_MIN), r + PEG_GAP + WALL_MIN); boolean(wc, pre[dst], "DIFFERENCE")   # hole + WALL_MIN must stay inside dst
    walls[f"{src}->{dst}@x{p0[0]:.1f}"] = round(stats(wc)[0], 3); bpy.data.objects.remove(wc)
for o in pre.values(): bpy.data.objects.remove(o)
for o in allp0.values(): fix_edges(o)
print("peg hole walls (mm3 outside, want 0)", walls); rep["peg_walls"] = walls
slide = {}                                            # assembly path: each brown part slides straight off the dress along its peg (sampled)
for k, dv in (("Head", (0, 0, 1)), ("Arm_L", (-1, 0, 0)), ("Arm_R", (1, 0, 0)), ("Legs", (0, 0, -1))):
    mx = 0.0
    for d in (0.3, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0):
        t = dup(parts[k], "s"); t.location = Vector(dv) * d; boolean(t, dress, "INTERSECT"); mx = max(mx, abs(stats(t)[0])); bpy.data.objects.remove(t)
    slide[k] = round(mx, 3)
print("slide-off overlap max (mm3, want 0)", slide); rep["slide"] = slide
parts["dress"] = dress; parts["trim_hem"] = white_sk
rep["dress"] = dict(version="v6 print split", waist=ZW, hem=ZH, hem_wave=HW, waist_axes=[AW, BW], hem_axes=[AH, BH], folds=NF, shell=TH, white_from_t=TB, white_proud=WP,
                    pegs=[dict(src=a, dst=b, p0=[round(v, 3) for v in p0], p1=[round(v, 3) for v in p1], r=r) for a, b, p0, p1, r in PEGS])

# ---- checks ----
allp = {**{k: v for k, v in parts.items()}, **pieces}
names = list(allp); clash = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a_, b_ = allp[names[i]], allp[names[j]]
        if not all(a_.bound_box) or not all(b_.bound_box): continue
        t = dup(a_, "c"); boolean(t, b_, "INTERSECT"); cv = stats(t)[0]; bpy.data.objects.remove(t)
        if abs(cv) > 0.01: clash[f"{names[i]}&{names[j]}"] = round(cv, 3)
rep["clash_over_0.01"] = clash; print("clashes", clash if clash else "none")
for k, o in parts.items():
    vv, nm = stats(o); rep[k] = dict(volume=round(vv, 2), nonmanifold=nm, size=[round(x, 2) for x in o.dimensions]); print(f"{k:16s} vol {vv:9.2f} nm {nm} size {rep[k]['size']}")
os.makedirs(OUT + "STL/Girl", exist_ok=True)
for f_ in os.listdir(OUT + "STL/Girl"):
    if f_.endswith(".stl"): os.remove(OUT + "STL/Girl/" + f_)
arr = {}; objs = list(parts.values()) + list(pieces.values())
for o in objs:
    me = o.data; me.calc_loop_triangles(); Vv = np.array([v.co[:] for v in me.vertices]); Tt = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64).reshape(-1, 3)
    arr[o.name + "_V"] = Vv; arr[o.name + "_T"] = Tt
    if len(Tt) == 0: continue
    a = Vv[Tt]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    rec = np.zeros(len(Tt), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = n; rec["v"] = a.reshape(-1, 9)
    open(OUT + f"STL/Girl/{o.name}.stl", "wb").write(b"\0" * 80 + np.uint32(len(Tt)).tobytes() + rec.tobytes())
bad = 0
for k in [k for k in arr if k.endswith("_T")]:
    Tt = arr[k]; e = np.sort(np.r_[Tt[:, [0, 1]], Tt[:, [1, 2]], Tt[:, [2, 0]]], 1); _, cc = np.unique(e, axis=0, return_counts=True); bad += int((cc != 2).sum())
empty = sum(1 for k in arr if k.endswith("_T") and len(arr[k]) == 0)
pw = max(rep["peg_walls"].values()); sl = max(rep["slide"].values()); ok = sl <= 0.05 and bad == 0 and empty == 0 and not clash and pw <= 0.01
print(f"CHECK parts {len(objs)} empty {empty} bad_edges {bad} clashes {len(clash)} peg_wall_out {pw:.3f} slide_max {sl:.3f} {'OK' if ok else 'FAIL'}")
np.savez_compressed(OUT + "Work/gb_girl_parts.npz", names=np.array([o.name for o in objs]), **arr)
json.dump(rep, open(OUT + "Work/gb_girl_report.json", "w"), indent=1)
cols = {"Body": (0.55, 0.28, 0.10), "Black": (0.03, 0.03, 0.03), "Red": (0.8, 0.05, 0.04), "White": (0.95, 0.92, 0.84), "DressWhite": (0.95, 0.92, 0.84)}
for o in objs: o.color = (*cols.get(o.name.split("_")[1], cols["Body"]), 1)
os.makedirs(REND, exist_ok=True)
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 1000, 1100
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.8, 0.8, 0.8)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 80
def shot(name, loc, tgt=(0, 0, 35)):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = REND + f"girl5_{name}.png"; bpy.ops.render.render(write_still=True)
shot("front", (0, -200, 35)); shot("oblique", (-120, -160, 90)); shot("side", (-200, 0, 35))
shot("back", (60, 200, 45))
shot("under", (-70, -150, -40), (0, 0, 14))
print("DONE parts", len(objs))
