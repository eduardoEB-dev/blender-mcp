"""BOY step 2 (v6: parabolic dome flank to the rim, no shelf) (headless Blender): body with glue slots + the 10 glue-in pieces, PRINT scale (raw x 0.773).
"C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_boy.py -- [out_root]
In : Work/gb_mesh.npz, Work/gb_boy_shapes.json (gb_boy_prep.py)
Out: Work/gb_boy_parts.npz (ASSEMBLED coords: x right, y back (front = -y), z up, feet on z 0), STL/Boy/*.stl (assembled coords),
     Work/gb_boy_report.json, Renders/2026-12-14_review/boy_build_{front,oblique,exploded}.png
Method (Concealed Assembly Joints rules: simple cutters, never the detailed exterior; Manifold solver; all cutters joined, one boolean):
  S = smooth front surface under the part: rays along +y, cells inside the slot outline re-filled from the ring around it
      (harmonic inpaint) -> the old bump is gone from S. HF(d) = heightfield block, top = S pushed d deeper in y, front face y -60.
  flat (black/red): v2 floor = plane fitted to S under the outline, pushed back so every point is >= DEPTH deep (tilted flat floor,
      even walls). slot = prism(slot, ..floor). leftover = old bump beside the slot (height over a re-fill), must be <= 0.15.
      piece = prism(outline, ..floor) - HF(top): FLAT BACK (prints back down); v3 top = original bump surface (gum-drop dome),
      >= EDGE proud at the rim.
  icing (white) v2: 2 all-round strips per limb (front / back) from gb_ice.json, built round the limb axis: groove S-DEPTH,
      piece S-DEPTH .. S+ICE_PROUD (rounded edge), back 0.03 off the floor (glue film). Front strips go in along +y, back strips along -y. Insertion = straight back (+y). Glue gap 0.15/side (gb_boy_prep.py)."""
import bpy, bmesh, sys, os, json, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = (argv[0].rstrip("/\\") + "/") if argv else P
DEPTH, EDGE, DIL, ICE_PROUD, STEP, SOLVER = 0.8, 0.3, 0.36, 0.6, 0.12, "MANIFOLD"   # EDGE rim, DIL = dome grown out to the outline     # EDGE = min rim height of the domed black/red pieces
J = json.load(open(OUT + "Work/gb_boy_shapes.json")); K = J["K"]; PARTS = J["parts"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
d = np.load(OUT + "Work/gb_mesh.npz"); V = d["v"] * K; ZOFF = float(-V[:, 2].min()); V[:, 2] += ZOFF     # feet on z 0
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
body = mesh_obj("Boy_Body", V, d["f"])
if stats(body)[0] < 0:
    bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(body.data); bm.free()
v0, nm0 = stats(body); print("body volume", round(v0, 1), "nonmanifold", nm0)
tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
Vb = np.array([v.co[:] for v in body.data.vertices])
def front_y(x, z):                          # first hit along +y from the front, None = miss
    h = tree.ray_cast(Vector((x, -60.0, z)), Vector((0, 1, 0)), 200.0); return None if h[0] is None else h[0].y
def zc(r): return [(x, z + ZOFF) for x, z in r]
def prism(name, ring, y0, y1):
    bm = bmesh.new(); r = zc(ring)
    a = [bm.verts.new((x, y0, z)) for x, z in r]; b = [bm.verts.new((x, y1, z)) for x, z in r]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    return from_bm(name, bm)
def prism_plane(name, ring, y0, fn):          # like prism, back face on the plane y = fn(x, z) (tilted flat back)
    bm = bmesh.new(); r = zc(ring)
    a = [bm.verts.new((x, y0, z)) for x, z in r]; b = [bm.verts.new((x, fn(x, z), z)) for x, z in r]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    return from_bm(name, bm)
def leftover(ring, xs, zs, Y, hit, ring_cells=12):  # old bump left beside the slot: height over a Laplace re-fill of slot + 1.5 mm
    ins = inside_mask(ring, xs, zs); big = nd_dilate(ins, ring_cells); S2 = Y.copy()
    for _ in range(3000):
        Sp = np.pad(S2, 1, mode="edge"); S2[big] = ((Sp[:-2, 1:-1] + Sp[2:, 1:-1] + Sp[1:-1, :-2] + Sp[1:-1, 2:]) / 4)[big]
    rg = big & ~ins & hit; return float((S2 - Y)[rg].max()) if rg.any() else 0.0
def nd_dilate(m, k):
    for _ in range(k):
        mp = np.pad(m, 1); m = m | mp[:-2, 1:-1] | mp[2:, 1:-1] | mp[1:-1, :-2] | mp[1:-1, 2:]
    return m
def nd_erode(m, k):
    return ~nd_dilate(~m, k)
def parab_dilate(h, R):                     # max_q h(q) - |p - q|^2 / 2R, separable: rows then columns (grid STEP)
    o = np.arange(h.shape[1]) * STEP; Dx = (o[:, None] - o[None]) ** 2 / (2 * R)
    a = (h[:, None, :] - Dx[None]).max(2)
    o = np.arange(h.shape[0]) * STEP; Dz = (o[:, None] - o[None]) ** 2 / (2 * R)
    return (a.T[:, None, :] - Dz[None]).max(2).T
def surface_grid(ring, margin=1.0):
    r = np.array(zc(ring)); x0, z0 = r.min(0) - margin; x1, z1 = r.max(0) + margin
    xs = np.arange(x0, x1 + STEP, STEP); zs = np.arange(z0, z1 + STEP, STEP)
    Y = np.full((len(zs), len(xs)), np.nan)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            y = front_y(x, z)
            if y is not None: Y[i, j] = y
    hit = ~np.isnan(Y)
    while np.isnan(Y).any():                 # misses (past the silhouette): copy the deepest neighbour outward
        Yp = np.pad(Y, 1, constant_values=np.nan); nb = np.stack([Yp[:-2, 1:-1], Yp[2:, 1:-1], Yp[1:-1, :-2], Yp[1:-1, 2:]])
        fill = np.isnan(Y) & (~np.isnan(nb)).any(0)
        if not fill.any(): Y[np.isnan(Y)] = 0.0; break
        Y[fill] = np.nanmax(nb, axis=0)[fill]
    return xs, zs, Y, hit
def smooth_surface(grid, ring, iters=3000):    # re-fill the cells under the outline from the ring around it (Laplace)
    xs, zs, Y, hit = grid; m = inside_mask(ring, xs, zs); S = Y.copy()
    for _ in range(iters):
        Sp = np.pad(S, 1, mode="edge"); S[m] = ((Sp[:-2, 1:-1] + Sp[2:, 1:-1] + Sp[1:-1, :-2] + Sp[1:-1, 2:]) / 4)[m]
    return xs, zs, S, hit
def hf_block(name, grid, dy, ymax):
    xs, zs, Y, _ = grid; top = np.minimum(Y + dy, ymax); nz, nx = top.shape; bm = bmesh.new()
    T = [[bm.verts.new((xs[j], top[i, j], zs[i])) for j in range(nx)] for i in range(nz)]
    B = [[bm.verts.new((xs[j], -60.0, zs[i])) for j in range(nx)] for i in range(nz)]
    for i in range(nz - 1):
        for j in range(nx - 1):
            bm.faces.new((T[i][j], T[i][j + 1], T[i + 1][j + 1], T[i + 1][j])); bm.faces.new((B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]))
    edge = [(0, j) for j in range(nx)] + [(i, nx - 1) for i in range(1, nz)] + [(nz - 1, j) for j in range(nx - 2, -1, -1)] + [(i, 0) for i in range(nz - 2, 0, -1)]
    for k in range(len(edge)):
        (a, b), (c, e) = edge[k], edge[(k + 1) % len(edge)]; bm.faces.new((T[a][b], B[a][b], B[c][e], T[c][e]))
    return from_bm(name, bm)
def inside_mask(ring, xs, zs):
    r = np.array(zc(ring)); X, Z = np.meshgrid(xs, zs); res = np.zeros(X.shape, bool)
    for (xa, za), (xb, zb) in zip(r, np.roll(r, -1, 0)):
        res ^= ((za > Z) != (zb > Z)) & (X < (xb - xa) * (Z - za) / (zb - za + 1e-12) + xa)
    return res
cutters, pieces, rep = [], {}, {}
for name, p in PARTS.items():
    g0 = surface_grid(p["slot"], margin=2.0); rem = leftover(p["slot"], *g0)
    g = smooth_surface(g0, p["slot"]); xs, zs, Y, hit = g
    if p["kind"] == "flat":
        mk = inside_mask(p["piece"], xs, zs); XX, ZZ = np.meshgrid(xs, zs)          # v2: floor = plane fitted to the face under the piece
        A = np.c_[XX[mk], ZZ[mk], np.ones(mk.sum())]; pa, pb, pc0 = np.linalg.lstsq(A, Y[mk], rcond=None)[0]
        C = pc0 + float((Y[mk] - A @ np.array([pa, pb, pc0])).max()) + DEPTH            # every point >= DEPTH deep
        fl = lambda x, z, d=0.0: pa * x + pb * z + C + d; dep = fl(XX[mk], ZZ[mk]) - Y[mk]
        c = prism_plane("cut_" + name, p["slot"], -59.0, fl); cutters.append(c); ytop = float(dep.max() + Y[mk].max()) + 5
        # v3 (user: gum drops): top = the ORIGINAL bump surface (dome), at least EDGE proud of the smooth body at the rim
        # v5 (user: no ledge, but the knot must stay a round ball): grow the ORIGINAL dome outward by DIL (grey dilation, round
        # disk) so it reaches the piece outline (outline = bump edge + ~0.3) with its shape kept; rim >= EDGE.
        hb = np.clip(Y - g0[2], 0, None); pm = inside_mask(p["piece"], xs, zs); k = int(round(DIL / STEP)); hd = hb.copy()
        oi = [(di, dj) for di in range(-k, k + 1) for dj in range(-k, k + 1) if di * di + dj * dj <= k * k]
        hp = np.pad(hb, k, mode="edge"); nz, nx = hb.shape
        for di, dj in oi: hd = np.maximum(hd, hp[k + di:k + di + nz, k + dj:k + dj + nx])
        # v6 (user: eyes/mouth/buttons still had a flat 0.3 shelf, 0.3-0.76 wide: circles grown past the bump > DIL): flanks of
        # the dome carried on outward by a PARABOLIC dilation (peak kept, flank falls d^2 / 2R), R = smallest per piece that
        # lifts every rim cell to >= EDGE -> dome slopes right to the outline, no flat ring. Bow already reaches -> unchanged.
        rim = pm & ~nd_erode(pm, 1); Rp = 0.0
        if hd[rim].min() < EDGE - 1e-3:
            lo_r, hi_r = 0.05, 200.0
            for _ in range(30):
                Rp = (lo_r * hi_r) ** 0.5
                if parab_dilate(hb, Rp)[rim].min() >= EDGE: hi_r = Rp
                else: lo_r = Rp
            Rp = hi_r; hd = np.maximum(hd, parab_dilate(hb, Rp))
        proud = np.where(pm, np.maximum(hd, EDGE), EDGE)
        top = hf_block("top_" + name, (xs, zs, Y - proud, hit), 0.0, ytop)
        pc = prism_plane(name, p["piece"], -59.0, fl); boolean(pc, top, "DIFFERENCE"); bpy.data.objects.remove(top)
        rep[name] = dict(plane=[float(pa), float(pb), float(C)], depth=[round(float(dep.min()), 2), round(float(dep.max()), 2)], dome_R=round(Rp, 2))
    rep[name]["leftover_mm"] = round(rem, 3)
    bm = bmesh.new(); bm.from_mesh(pc.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
    be = [e for e in bm.edges if e.is_boundary]
    if be: bmesh.ops.holes_fill(bm, edges=be, sides=0)                 # sliver hole from the tilted back (button_top v2)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    e4 = [e for e in bm.edges if len(e.link_faces) == 4]                    # two sheets touching on one edge (button_top v2) -> split
    if e4: bmesh.ops.split_edges(bm, edges=e4)
    bm.to_mesh(pc.data); bm.free()
    pc.name = f"Boy_{p['colour']}_{name}"; pieces[name] = pc; vv, nm = stats(pc)
    rep[name].update(colour=p["colour"], volume=round(vv, 3), nonmanifold=nm, size=[round(x, 2) for x in pc.dimensions])
    print(f"{p['colour']:5s} {name:12s} vol {vv:8.3f} nonmanifold {nm} size {rep[name]['size']} depth {rep[name].get('depth', '-')} R {rep[name].get('dome_R', 0)} leftover {rem:.2f}")

# ---- white icing v2: all-round strips (gb_ice_prep.py), 2 per limb (front / back), built in the limb's own coordinates ----
# point (u, t, w) of a strip outline -> theta = u / rm, radius = lo + w (hi - lo) from the re-filled surface S (old ridge removed).
ICE = json.load(open(OUT + "Work/gb_ice.json"))
def band_solid(name, ring, L, lo_d, hi_fn):
    bm = bmesh.new(); vs = [bm.verts.new((u, t, 0.0)) for u, t in ring]; f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="BEAUTY")
    for _ in range(8):                                                   # fine triangles so the strip follows the limb
        long = [e for e in bm.edges if e.calc_length() > 0.6]   # 0.6 mm: chord error < 0.01 on a 6 mm limb (0.25 made 1M tris/plate)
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
    c0, d, e1, e2 = (np.array(L[k]) for k in ("c0", "d", "e1", "e2"))
    rad = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2; base = c0 + V2[:, 1:2] * d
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
        name = q["name"]
        c = band_solid("cut_" + name, q["slot"], L, -DEPTH, lambda dd: np.full_like(dd, 1.5)); cutters.append(c)
        pc = band_solid(name, q["piece"], L, -DEPTH + 0.03, lambda dd: ICE_PROUD * np.clip(0.55 + 0.45 * dd / 0.5, 0, 1))   # rounded top edge
        pc.name = f"Boy_White_{name}"; pieces[name] = pc; vv, nm = stats(pc)
        rep[name] = dict(colour="White", kind="ice", limb=limb, side=q["side"], insert=q["insert"], leftover_mm=q["leftover_mm"],
                         volume=round(vv, 3), nonmanifold=nm, size=[round(x, 2) for x in pc.dimensions])
        print(f"White {name:22s} vol {vv:8.3f} nonmanifold {nm} size {rep[name]['size']} leftover {q['leftover_mm']:.2f}")
for c in cutters[1:]:
    boolean(cutters[0], c, "UNION"); bpy.data.objects.remove(c)
boolean(body, cutters[0], "DIFFERENCE"); bpy.data.objects.remove(cutters[0])
vb, nmb = stats(body); rep["Boy_Body"] = dict(volume=round(vb, 1), removed=round(v0 - vb, 1), nonmanifold=nmb, size=[round(x, 2) for x in body.dimensions])
print("BODY vol", round(vb, 1), "removed", round(v0 - vb, 1), "nonmanifold", nmb, "size", rep["Boy_Body"]["size"])
for name, pc in pieces.items():                 # clash = volume of piece & slotted body (want ~0; 0.15 gap all round)
    t = pc.copy(); t.data = pc.data.copy(); sc.collection.objects.link(t); boolean(t, body, "INTERSECT")
    cv = stats(t)[0]; bpy.data.objects.remove(t); rep[name]["clash_mm3"] = round(cv, 3); print(f"clash {name:12s} {cv:.3f} mm3")
for name, pc in pieces.items():                 # trap = body hit when an icing strip slides 1 mm back out along its insertion (info)
    if rep[name].get("kind") != "ice": continue
    t = pc.copy(); t.data = pc.data.copy(); sc.collection.objects.link(t)
    t.data.transform(Matrix.Translation((0, -1.0 if rep[name]["insert"] == "+y" else 1.0, 0)))
    boolean(t, body, "INTERSECT"); rep[name]["trap_mm3"] = round(stats(t)[0], 3); bpy.data.objects.remove(t)
    print(f"trap  {name:22s} {rep[name]['trap_mm3']:.3f} mm3 (slid out 1 mm)")
os.makedirs(OUT + "STL/Boy", exist_ok=True); arr = {}
for o in [body] + list(pieces.values()):
    me = o.data; me.calc_loop_triangles(); Vv = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64).reshape(-1, 3)
    arr[o.name + "_V"] = Vv; arr[o.name + "_T"] = T
    if len(T) == 0: continue
    a = Vv[T]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    rec = np.zeros(len(T), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = n; rec["v"] = a.reshape(-1, 9)
    open(OUT + f"STL/Boy/{o.name}.stl", "wb").write(b"\0" * 80 + np.uint32(len(T)).tobytes() + rec.tobytes())
bad = 0
for k in [k for k in arr if k.endswith("_T")]:
    T = arr[k]; e = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); _, c = np.unique(e, axis=0, return_counts=True); bad += int((c != 2).sum())
empty = sum(1 for k in arr if k.endswith("_T") and len(arr[k]) == 0); cmax = max(rep[n]["clash_mm3"] for n in pieces)
lmax = max(rep[n]["leftover_mm"] for n in pieces)
print(f"CHECK parts {len(pieces) + 1} empty {empty} bad_edges {bad} clash_max {cmax:.3f} leftover_max {lmax:.2f} {'OK' if lmax <= 0.15 else 'FAIL'}")
np.savez_compressed(OUT + "Work/gb_boy_parts.npz", names=np.array([body.name] + [p.name for p in pieces.values()]), **arr)
json.dump(rep, open(OUT + "Work/gb_boy_report.json", "w"), indent=1)
cols = {"Body": (0.55, 0.28, 0.10), "Black": (0.03, 0.03, 0.03), "Red": (0.8, 0.05, 0.04), "White": (0.95, 0.92, 0.84)}
for o in [body] + list(pieces.values()):
    k = "Body" if o is body else o.name.split("_")[1]; o.color = (*cols[k], 1)
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 1000, 1100
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.8, 0.8, 0.8)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 80
def shot(name, loc, tgt=(0, 0, 35)):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = OUT + f"Renders/2026-12-14_review/boy_build_{name}.png"; bpy.ops.render.render(write_still=True)
shot("front", (0, -200, 35)); shot("oblique", (-120, -160, 90))
for pc in pieces.values(): pc.location.y -= 12
cam.data.ortho_scale = 95; shot("exploded", (-150, -140, 80))
print("DONE parts", len(pieces) + 1)
