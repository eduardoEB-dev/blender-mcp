"""Relief heightfield piece: front raycast of Tripo src -> solid, flat back, snapped outline, texture colours.
Run: python -I hl.py <blend> relief_hf.py <Piece>   (config hf.json, placement place.json; saves blend)
Bow: back plane auto, depth squashed to cfg depth. Base: flat field (r < rim inner), flat back, pockets for pieces."""
import bpy, json, sys, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts"; W = os.path.join(D, "..", "Work")
piece = sys.argv[sys.argv.index("--") + 2]
C = json.load(open(os.path.join(D, "hf.json")))[piece]; P = json.load(open(os.path.join(D, "place.json")))
src = bpy.data.objects[C["src"]]; me = src.data; st = C["step"]
bvh = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
x0, z0 = co[:, 0].min() - 2 * st, co[:, 2].min() - 2 * st
NX = int((co[:, 0].max() + 2 * st - x0) / st) + 1; NZ = int((co[:, 2].max() + 2 * st - z0) / st) + 1
Y0 = float(co[:, 1].min()) - 5.0; DIR = Vector((0, 1, 0)); rc = bvh.ray_cast
def cast(x, z):
    loc, n, idx, d = rc(Vector((x, Y0, z)), DIR)
    return (loc.y, idx) if loc is not None else (None, -1)
H = np.full((NZ, NX), np.nan); F = np.full((NZ, NX), -1, np.int64)
for j in range(NZ):
    z = z0 + j * st
    for i in range(NX):
        y, f = cast(x0 + i * st, z)
        if f >= 0: H[j, i] = y; F[j, i] = f
M = F >= 0
# clean mask: drop pixels with < 2 of 4 neighbours, fill pixels with >= 3 (repeat)
def nb4(m):
    p = np.pad(m, 1); return p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
for _ in range(4):
    n = nb4(M); M = (M & (n >= 2)) | (~M & (n >= 3))
holes = M & (F < 0)          # filled pixels: give them neighbour data
if holes.any():
    for j, i in zip(*np.nonzero(holes)):
        y, f = cast(x0 + i * st, z0 + j * st)
        if f < 0:
            win = H[max(j-1,0):j+2, max(i-1,0):i+2]; y = np.nanmean(win)
            f = F[max(j-1,0):j+2, max(i-1,0):i+2].max()
        H[j, i] = y; F[j, i] = f
# texture label per hit face: 1 navy, 2 gold
img = next(n.image for m in me.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
fi = F[M]; fuv = (uv[ls[fi]] + uv[ls[fi] + 1] + uv[ls[fi] + 2]) / 3
col = px[np.clip((fuv[:, 1] % 1) * h, 0, h - 1).astype(int), np.clip((fuv[:, 0] % 1) * w, 0, w - 1).astype(int), :3]
L = np.zeros((NZ, NX), np.int8); L[M] = np.where(col[:, 0] - col[:, 2] > 0.1, 2, 1)
def box(a, k):
    r = k // 2; p = np.pad(a, r + 1).astype(np.float64).cumsum(0).cumsum(1)
    return p[k:, k:][:a.shape[0], :a.shape[1]] - p[:-k, k:][:a.shape[0], :a.shape[1]] - p[k:, :-k][:a.shape[0], :a.shape[1]] + p[:-k, :-k][:a.shape[0], :a.shape[1]]
k = C["maj"]; g = box(L == 2, k); nv = box(L == 1, k); L[M] = np.where(g[M] > nv[M], 2, 1)
print(f"@@ {piece}: grid {NX}x{NZ} step {st}, mask px {M.sum()}, gold {(L==2).sum()/M.sum()*100:.1f} %")
# vertices: grid points in mask, boundary ones snapped to true silhouette
J, I = np.nonzero(M); VX = x0 + I * st; VZ = z0 + J * st; VH = H[J, I].copy(); VL = L[J, I].copy()
vid = np.full((NZ, NX), -1, np.int64); vid[J, I] = np.arange(len(J))
pm = np.pad(M, 1); nsn = 0
for v in np.nonzero(nb4(M)[J, I] < 4)[0]:
    j, i = J[v], I[v]; d = np.zeros(2)
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if not pm[j + 1 + dj, i + 1 + di]: d += (di, dj)
    if not d.any(): continue
    d /= np.linalg.norm(d); lo, hi, yb = 0.0, st, VH[v]
    y, f = cast(VX[v] + d[0] * hi, VZ[v] + d[1] * hi)
    if f >= 0: continue
    for _ in range(7):
        t = (lo + hi) / 2; y, f = cast(VX[v] + d[0] * t, VZ[v] + d[1] * t)
        if f >= 0: lo, yb = t, y
        else: hi = t
    VX[v] += d[0] * lo; VZ[v] += d[1] * lo; VH[v] = yb; nsn += 1
# piece transform of the front height
if "depth" in C:                                     # relief piece: squash to depth
    yback = float(np.nanpercentile(VH, 99.5)) + 0.2
    dd = np.clip(yback - VH, 0, None); kk = C["depth"] / dd.max(); gm = C.get("gamma", 1.0)
    VH = yback - (C["min_t"] + (C["depth"] - C["min_t"]) * (dd / dd.max()) ** gm)
    print(f"@@ {piece}: back plane y {yback:.2f}, src depth {dd.max():.2f} -> {C['depth']}, min {C['min_t']}, gamma {gm}")
else:                                                # base: flat field + pockets
    yback = C["back"]; yf = C["field_y"]
    xc = (co[:, 0].min() + co[:, 0].max()) / 2; zc = co[:, 2].min() + (co[:, 0].max() - co[:, 0].min()) / 2
    r = np.hypot(VX - xc, VZ - zc)
    sel = (VL == 2) & (r > 30) & (VZ < zc + 30); rin = float(np.percentile(r[sel], 1))
    VH = np.where(r < rin, yf, np.minimum(VH, yf)); VL[r < rin] = 1
    VH = np.minimum(VH, yback - 0.5)
    print(f"@@ Base: disc centre ({xc:.2f},{zc:.2f}), rim inner r {rin:.2f}, field y {yf}, back y {yback}")
    for pk in C.get("pockets", []):
        Q = np.load(os.path.join(W, f"{pk['piece']}_hf.npz")); loc = P[pk["piece"]]["loc"]
        qm = Q["mask"]; qs = float(Q["step"]); rr = int(math.ceil(pk["clear"] / qs))
        for _ in range(rr): qm = qm | (nb4(qm) > 0)
        qi = np.round((VX - loc[0] - Q["x0"]) / qs).astype(int); qj = np.round((VZ - loc[2] - Q["z0"]) / qs).astype(int)
        ok = (qi >= 0) & (qi < qm.shape[1]) & (qj >= 0) & (qj < qm.shape[0]); inp = np.zeros(len(VX), bool)
        inp[ok] = qm[qj[ok], qi[ok]]; yp = yf + pk["depth"]
        VH[inp] = np.maximum(VH[inp], yp); VL[inp] = 1
        P[pk["piece"]]["loc"][1] = round(yp - float(Q["yback"]), 4)
        print(f"@@ Base: pocket {pk['piece']} {inp.sum()} px, floor y {yp:.2f}, {pk['piece']} loc y -> {P[pk['piece']]['loc'][1]}")
    json.dump(P, open(os.path.join(D, "place.json"), "w"), indent=1)
# triangles
T = []
a, b, c, d = vid[:-1, :-1], vid[:-1, 1:], vid[1:, 1:], vid[1:, :-1]   # a=(j,i) b=(j,i+1) c=(j+1,i+1) d=(j+1,i): CCW in x,z
A, B, Cc, Dd = (q.ravel() for q in (a, b, c, d)); ina = np.stack([A, B, Cc, Dd], 1) >= 0; cnt = ina.sum(1)
f4 = cnt == 4; T += [np.stack([A[f4], B[f4], Cc[f4]], 1), np.stack([A[f4], Cc[f4], Dd[f4]], 1)]
for miss, tri in ((0, (B, Cc, Dd)), (1, (A, Cc, Dd)), (2, (A, B, Dd)), (3, (A, B, Cc))):
    s = (cnt == 3) & ~ina[:, miss]; T.append(np.stack([t[s] for t in tri], 1))
T = np.concatenate(T); nV = len(VX)
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.minimum(e[:, 0], e[:, 1]) * nV + np.maximum(e[:, 0], e[:, 1])
u, inv, ec = np.unique(key, return_inverse=True, return_counts=True); bnd = ec[inv] == 1
BE = e[bnd]; BL = np.tile(np.arange(len(T)), 3)[bnd]
TL = np.where((VL[T] == 2).sum(1) >= 2, 2, 1)
a3 = np.stack([VX, VH, VZ], 1)[T]; nr3 = np.cross(a3[:, 1] - a3[:, 0], a3[:, 2] - a3[:, 0])
fy = np.abs(nr3[:, 1]) / np.maximum(np.linalg.norm(nr3, axis=1), 1e-12); steep = fy < C.get("steep", 0.7)
TL = np.where(steep, VL[T[np.arange(len(T)), np.argmin(VH[T], 1)]], TL)      # steep wall = colour of its top (front-most) corner
if "field_y" in C: TL[np.abs(VH[T] - C["field_y"]).max(1) < 1e-6] = 1           # flat field always NeonCity
print(f"@@ {piece}: steep tris {steep.sum()} ({steep.mean()*100:.1f} %) coloured from their top edge")
# verts: top, back, (mid band)
V = [np.stack([VX, VH, VZ], 1), np.stack([VX, np.full(nV, yback), VZ], 1)]
Ft = [T, T[:, ::-1] + nV]; Fm = [TL, np.ones(len(T), int)]
bu, bv = BE[:, 0], BE[:, 1]
if C["band"] > 0:
    ym = np.minimum(np.maximum(yback - C["band"], VH + 0.05), yback - 0.05)
    V.append(np.stack([VX, ym, VZ], 1)); m0 = 2 * nV
    Ft += [np.stack([bv, bu, bu + m0], 1), np.stack([bv, bu + m0, bv + m0], 1),
           np.stack([bv + m0, bu + m0, bu + nV], 1), np.stack([bv + m0, bu + nV, bv + nV], 1)]
    Fm += [TL[BL], TL[BL], np.ones(len(BE), int), np.ones(len(BE), int)]
else:
    Ft += [np.stack([bv, bu, bu + nV], 1), np.stack([bv, bu + nV, bv + nV], 1)]; Fm += [TL[BL], TL[BL]]
V = np.concatenate(V); Ft = np.concatenate(Ft); Fm = np.concatenate(Fm) - 1   # 0 NeonCity, 1 Gold
# drop unused verts
used = np.zeros(len(V), bool); used[Ft.ravel()] = True; remap = np.cumsum(used) - 1; V = V[used]; Ft = remap[Ft]
np.savez_compressed(os.path.join(W, f"{piece}_hf.npz"), mask=M, x0=x0, z0=z0, step=st, yback=yback)
# blender object
old = bpy.data.objects.get(C["out"])
if old: bpy.data.objects.remove(old)
m = bpy.data.meshes.new(C["out"]); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.ravel().astype(np.float32))
m.loops.add(Ft.size); m.loops.foreach_set("vertex_index", Ft.ravel().astype(np.int32))
m.polygons.add(len(Ft)); m.polygons.foreach_set("loop_start", np.arange(0, Ft.size, 3, dtype=np.int32))
m.update(calc_edges=True)
for nm, rgb in (("NeonCity", (0.05, 0.1, 0.55, 1)), ("Gold", (0.95, 0.7, 0.1, 1))):
    mt = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mt.diffuse_color = rgb; m.materials.append(mt)
m.polygons.foreach_set("material_index", Fm.astype(np.int32))
o = bpy.data.objects.new(C["out"], m)
col = bpy.data.collections.get("Print") or bpy.data.collections.new("Print")
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
col.objects.link(o); o.location = P.get(piece, {}).get("loc", (0, 0, 0))
src.hide_render = True; src.hide_set(True)
for pk in C.get("pockets", []):
    po = bpy.data.objects.get(json.load(open(os.path.join(D, "hf.json")))[pk["piece"]]["out"])
    if po: po.location = P[pk["piece"]]["loc"]
eidx = np.empty(len(m.loops), np.int64); m.loops.foreach_get("edge_index", eidx)
nm_e = int((np.bincount(eidx, minlength=len(m.edges)) != 2).sum())
dims = V.max(0) - V.min(0)
print(f"@@ {C['out']}: verts {len(V)}, tris {len(Ft)}, nonmanifold edges {nm_e}, snapped {nsn}, size {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} (x, depth, z)")
bpy.ops.wm.save_mainfile(compress=True); print("@@ saved")
