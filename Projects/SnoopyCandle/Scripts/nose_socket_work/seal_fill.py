# Fill stage (exec'd from seal.py global scope): CDT + TPS height + harmonic boundary residual; build DST; checks; viewport. NEVER saves.
import math
def tps_ev(model, Y):
    X, sol = model; d = np.linalg.norm(Y[:, None] - X[None], axis=2); K = np.where(d > 0, d * d * np.log(d + 1e-12), 0)
    return K @ sol[:len(X)] + sol[len(X)] + Y @ sol[len(X) + 1:]
def inpoly(P, poly):
    x, y = P[:, 0], P[:, 1]; ins = np.zeros(len(P), bool); j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        c = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-30) + xi); ins ^= c; j = i
    return ins
nbd = len(co2)
gx = []
for j, yy in enumerate(np.arange(B2[:, 1].min(), B2[:, 1].max(), H * 0.866)):
    for xx in np.arange(B2[:, 0].min(), B2[:, 0].max(), H) + (H / 2 if j % 2 else 0): gx.append((xx, yy))
gx = np.array(gx); gx = gx[inpoly(gx, B2)]
for p in gx:
    if kd.find((p[0], p[1], 0))[2] >= 0.75 * H: co2.append(Vector((p[0], p[1])))
vo, eo, fo, ovi, oei, ofi = delaunay_2d_cdt(co2, cons, [], 3, 1e-7, True)
print("CDT pts", len(co2), "out v", len(vo), "faces", len(fo))
X2 = np.array([[v.x, v.y] for v in vo])
bidx = {}
for k in range(len(vo)):
    o = [i for i in ovi[k] if i < nbd]
    if o: bidx[k] = o[0]
# 2D Laplacian relax of interior points (boundary fixed), reject step if any triangle flips
FA = np.array([f for f in fo if len(f) == 3]); fixed = np.array([k in bidx for k in range(len(vo))])
def areas(X): a, b, c = X[FA[:, 0]], X[FA[:, 1]], X[FA[:, 2]]; return (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
sg0 = np.sign(areas(X2)); rr0 = np.concatenate([FA[:, [0, 1]], FA[:, [1, 2]], FA[:, [2, 0]]]); rr0 = np.concatenate([rr0, rr0[:, ::-1]])
rr0 = np.unique(rr0, axis=0); dg = np.bincount(rr0[:, 0], minlength=len(vo)).astype(float); dg[dg == 0] = 1
acc = 0
for it in range(RELAX):
    avg = np.stack([np.bincount(rr0[:, 0], weights=X2[rr0[:, 1], k], minlength=len(vo)) / dg for k in (0, 1)], 1)
    Xn = np.where(fixed[:, None], X2, X2 * 0.5 + avg * 0.5)
    if np.all(np.sign(areas(Xn)) == sg0) and np.all(np.abs(areas(Xn)) > 1e-6): X2 = Xn; acc += 1
    else: break
print("2D relax steps accepted", acc)
# heights: TPS + harmonic residual
zf = tps_ev(model, X2)
zb = np.array([fr(seq[bidx[k]].co)[2] if k in bidx else 0 for k in range(len(vo))])
isb = np.array([k in bidx for k in range(len(vo))])
r = np.where(isb, zb - zf, 0.0)
print("boundary residual rms %.3f max %.3f" % (np.sqrt((r[isb] ** 2).mean()), np.abs(r[isb]).max()))
nbr = [set() for _ in vo]
for f in fo:
    for a in range(len(f)):
        x, y = f[a], f[(a + 1) % len(f)]; nbr[x].add(y); nbr[y].add(x)
rows = np.concatenate([[i] * len(s_) for i, s_ in enumerate(nbr)]).astype(int); cols = np.concatenate([sorted(s_) for s_ in nbr]).astype(int)
deg = np.bincount(rows, minlength=len(vo)).astype(float); deg[deg == 0] = 1
for it in range(20000):
    rn = np.bincount(rows, weights=r[cols], minlength=len(vo)) / deg; rn[isb] = r[isb]
    if np.abs(rn - r).max() < 1e-7: break
    r = rn
z = zf + r
inN = np.hypot(X2[:, 0], X2[:, 1]) < RN(np.arctan2(X2[:, 1], X2[:, 0]))
print("harmonic iters", it, "| patch z (+ = behind seat plane): min %.2f max %.2f; inside nose outline: min %.2f max %.2f" % (z.min(), z.max(), z[inN].min(), z[inN].max()))
# build verts/faces (reverse CDT winding: CCW in (u,w) => normal +n = into head)
vmap = {}
for k in range(len(vo)):
    vmap[k] = seq[bidx[k]] if k in bidx else bm.verts.new(Vector(to3(X2[k, 0], X2[k, 1], z[k])))
newf = []
for f in fo:
    vs = [vmap[k] for k in reversed(f)]
    if len(set(vs)) == 3:
        try: newf.append(bm.faces.new(vs))
        except ValueError: pass
bm.normal_update(); bm.edges.ensure_lookup_table()
# orientation check against old neighbours along the loop
bad = sum(1 for v in seq for e in v.link_edges if len(e.link_faces) == 2 and not e.is_contiguous)
if bad > len(seq):
    for f in newf: f.normal_flip()
    bm.normal_update(); print("flipped patch winding")
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
print("patch faces", len(newf), "| head nonmanifold %d open %d inconsistent winding %d" % (nm, op, wn))
# quality
def minang(f):
    p = [v.co for v in f.verts]; a = []
    for i in range(3):
        e1 = p[(i + 1) % 3] - p[i]; e2 = p[(i + 2) % 3] - p[i]
        a.append(math.degrees(e1.angle(e2, 0)))
    return min(a)
ma = np.array([minang(f) for f in newf]); print("patch min angle p1 %.1f min %.1f | degenerate area<1e-6: %d" % (np.percentile(ma, 1), ma.min(), sum(f.calc_area() < 1e-6 for f in newf)))
ps = set(newf)
def dh(edges):
    return np.array([math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for e in edges if len(e.link_faces) == 2])
pe = set(e for f in newf for e in f.edges)
inner = [e for e in pe if all(g in ps for g in e.link_faces)]
seam = [e for e in pe if any(g not in ps for g in e.link_faces)]
ringE = []
lim_s = set(v.index for v in bm.verts if False)
for f in bm.faces:
    if f in ps: continue
    c = fr(f.calc_center_median()); rr_ = math.hypot(c[0], c[1])
    if (lambda L: L + 0.5 < rr_ < L + 4)(RN(math.atan2(c[1], c[0])) + float(band_of(math.atan2(c[1], c[0])))) and abs(c[2]) < 8:
        ringE.extend(f.edges)
for lab, E in [("patch interior", inner), ("seam", seam), ("ref ring (untouched skin 0.5-4 mm out)", list(set(ringE)))]:
    D = dh(E); print("dihedral %s: n %d p50 %.1f p95 %.1f max %.1f" % (lab, len(D), np.percentile(D, 50), np.percentile(D, 95), D.max()))
# self-intersection: patch vs local head faces
LF = [f for f in bm.faces if np.linalg.norm(fr(f.calc_center_median())[:2]) < 24]
LVv = list({v for f in LF for v in f.verts}); lix = {v: i for i, v in enumerate(LVv)}   # local remap (new bm verts have index -1 -> crash)
T = BVHTree.FromPolygons([v.co.copy() for v in LVv], [[lix[v] for v in f.verts] for f in LF])
crs = sum(1 for i, j in T.overlap(T) if i < j and (LF[i] in ps or LF[j] in ps) and not set(LF[i].verts) & set(LF[j].verts))
print("crossings involving patch:", crs)
# key clearance: keys vs patch (keys pass through seat plane; report how far key tops poke past patch)
for kn in ["V5_GlueKey12", "V5_GlueKey13"]:
    KQ = fr([bpy.data.objects[kn].matrix_world @ v.co for v in bpy.data.objects[kn].data.vertices])
    zk = tps_ev(model, KQ[:, :2]); print(kn, "front face z %.2f vs patch surface there ~%.2f (patch must be recut)" % (KQ[:, 2].min(), np.median(zk)))
# object
old = bpy.data.objects.get(DST)
if old: m_ = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m_)
me = bpy.data.meshes.new(DST); bm.to_mesh(me); bm.free()
me.polygons.foreach_set("use_smooth", [False] * len(me.polygons)); me.update()
for i, mt in enumerate(src.data.materials): me.materials.append(mt)
dup = bpy.data.objects.new(DST, me); dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
for c in src.users_collection: c.objects.link(dup)
# viewport
src.hide_set(True); dup.hide_set(False)
for nm_ in ["_TMP_V5_PlushNose_BackSmooth", "V5_PlushNose", "V5_GlueKey12", "V5_GlueKey13"]:
    bpy.data.objects[nm_].hide_set(True)
from mathutils import Quaternion, Matrix
pc = Vector(to3(0, 0, -1.0))
fwd = Vector(n); upv = Vector(-w) if False else Vector((0, 0, 1))
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; sp.shading.type = 'SOLID'
            r3 = sp.region_3d; r3.view_location = pc; r3.view_distance = 70; r3.view_perspective = 'PERSP'
            dirv = (fwd * 0.85 + Vector((0, 0, 0.25))).normalized()  # look along +n (from front), slightly from above
            r3.view_rotation = (dirv).to_track_quat('-Z', 'Y')
print("DST", DST, "verts", len(me.vertices), "| shown; source head, nose, keys hidden. NOT SAVED")
