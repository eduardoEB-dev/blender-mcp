# Relief on hidden nose socket walls of a dup of _NoseRecut. Globals: REL (mm), T0, T1 (taper from rim, mm), TOL (on-hull tol). NEVER saves.
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
SRC = "_TMP_Head_V5SmoothEyes_NoseRecut"; DST = "_TMP_Head_V5SmoothEyes_NoseRelief"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
nV = Vector(n); C3 = Vector(cen)
src = bpy.data.objects[SRC]; assert src.matrix_world == src.matrix_world.Identity(4)
o = bpy.data.objects.get(DST)
if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
hull = bpy.data.objects["_CUT_NoseHull"]
TH = BVHTree.FromPolygons([hull.matrix_world @ v.co for v in hull.data.vertices], [tuple(p.vertices) for p in hull.data.polygons])
bm = bmesh.new(); bm.from_mesh(src.data); bm.normal_update()
def loc(v): return (v.co - C3).length < 24
# ---- 1: zero-area face fix
deg = [f for f in bm.faces if loc(f.verts[0]) and f.calc_area() < 1e-6]
print("zero-area faces", len(deg))
for f in (deg if FIXDEG else []):
    if not f.is_valid: continue
    es = sorted(f.edges, key=lambda e: e.calc_length()); print("  T1 edges", [round(e.calc_length(), 6) for e in es], flush=True)
    bk = bm.copy(); c0 = {v: v.co.copy() for v in f.verts}
    if es[0].calc_length() < 1e-3:
        bmesh.ops.pointmerge(bm, verts=list(es[0].verts), merge_co=(es[0].verts[0].co + es[0].verts[1].co) / 2); how = "collapse short edge %.2e" % es[0].calc_length()
    else:
        Le = es[-1]; ln = Le.calc_length(); A_, B_ = Le.verts; Cv = [v for v in f.verts if v not in (A_, B_)][0]
        fac = (Cv.co - A_.co).dot(B_.co - A_.co) / (ln * ln)
        ne_, nv_ = bmesh.utils.edge_split(Le, A_, fac)
        bmesh.ops.triangulate(bm, faces=[g for g in nv_.link_faces if len(g.verts) > 3])
        bmesh.ops.pointmerge(bm, verts=[nv_, Cv], merge_co=Cv.co.copy())
        how = "cap: split long edge %.4f at opposite vert, merged" % ln
    print('  T2', how, flush=True)
    bmesh.ops.delete(bm, geom=[g for g in bm.faces if g.is_valid and loc(g.verts[0]) and g.calc_area() < 1e-12], context='FACES_ONLY')
    print('  T3', flush=True)
    bm.normal_update()
    okm = not any(not e.is_manifold for e in bm.edges) and not any(e.is_boundary for e in bm.edges)
    if not okm: bm.free(); bm = bk; print("  zero-area fix reverted (", how, ")")
    else: bk.free(); print("  zero-area fixed:", how, "max vert move %.2e" % max([(v.co - c).length for v, c in c0.items() if v.is_valid] or [0]))
bm.normal_update()
print("zero-area faces after", sum(1 for f in bm.faces if loc(f.verts[0]) and f.calc_area() < 1e-6))
# ---- 2: classify verts
onhull = {}
for v in bm.verts:
    if not loc(v): continue
    h = TH.find_nearest(v.co)
    if h[0] is not None and h[3] < TOL: onhull[v] = h
def zz(v): return float(fr(v.co)[2])
KB = []
for kn in ["V5_GlueKey12", "V5_GlueKey13"]:
    KQ = np.array([fr(bpy.data.objects[kn].matrix_world @ v.co) for v in bpy.data.objects[kn].data.vertices]); KB.append((KQ[:, 0].min() - 1.2, KQ[:, 0].max() + 1.2, KQ[:, 1].min() - 1.2, KQ[:, 1].max() + 1.2))
def nearK(v): c = fr(v.co); return any(a < c[0] < b and e < c[1] < d for a, b, e, d in KB)
# nose flat-back outline radius per angle (from hull verts on back plane with an edge leaving the plane)
HV = np.array([fr(hull.matrix_world @ v.co) for v in hull.data.vertices])
he = np.array([e.vertices[:] for e in hull.data.edges]); onp = np.abs(HV[:, 2]) < 1e-4
ov = np.unique(he[(onp[he[:, 0]] & ~onp[he[:, 1]]) | (~onp[he[:, 0]] & onp[he[:, 1]])].ravel()); ov = ov[onp[ov]]
oph = np.arctan2(HV[ov, 1], HV[ov, 0]); orr = np.hypot(HV[ov, 0], HV[ov, 1]); oo = np.argsort(oph)
def ROUT(phi): return np.interp(phi, np.r_[oph[oo] - 2 * np.pi, oph[oo], oph[oo] + 2 * np.pi], np.r_[orr[oo], orr[oo], orr[oo]])
wall = {v for v in onhull if zz(v) < -ZW and not nearK(v)}
def rr_(v): c = fr(v.co); return math.hypot(c[0], c[1]), math.atan2(c[1], c[0])
floor_edge = set()
for v in onhull:
    if abs(zz(v)) <= ZW and not nearK(v) and any(e.other_vert(v) in wall for e in v.link_edges):
        r_, p_ = rr_(v)
        if r_ > ROUT(p_) - 0.05: floor_edge.add(v)
rim = {v for v in wall if any((e.other_vert(v) not in onhull) and zz(e.other_vert(v)) < -ZW for e in v.link_edges)}
print("outline verts on hull %d; floor-edge rho - outline: min %.3f" % (len(ov), min([rr_(v)[0] - ROUT(rr_(v)[1]) for v in floor_edge] or [0])))
print("wall verts %d, floor-edge verts %d, rim verts %d" % (len(wall), len(floor_edge), len(rim)))
from mathutils.kdtree import KDTree
kr = KDTree(len(rim))
for i, v in enumerate(rim): kr.insert(v.co, i)
kr.balance()
def ss(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
mv = {}
for v in wall | floor_edge:
    d = kr.find(v.co)[2]
    a = REL * ss((d - T0) / (T1 - T0))
    if a <= 0: continue
    if v in floor_edge:
        r = fr(v.co); dv = Vector(u * r[0] + w * r[1]).normalized()   # in-plane radial: floor stays at z=0
    else:
        dv = -v.normal.normalized()                                       # into head material (away from nose void)
    mv[v] = dv * a
bm.normal_update()
co0 = {v: v.co.copy() for v in mv}
for v, d in mv.items(): v.co += d
mags = np.array([d.length for d in mv.values()])
print("moved %d verts: max %.4f, full-relief (>=0.039) %d" % (len(mv), mags.max(), (mags >= 0.039).sum()))
bm.normal_update()
nm = sum(not e.is_manifold for e in bm.edges); op = sum(e.is_boundary for e in bm.edges); wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
me = bpy.data.meshes.new(DST); bm.to_mesh(me); bm.free()
me.polygons.foreach_set("use_smooth", [False] * len(me.polygons)); me.update()
for mt in src.data.materials: me.materials.append(mt)
dup = bpy.data.objects.new(DST, me); dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
for c in src.users_collection: c.objects.link(dup)
print("RELIEF %s: verts %d | nonmanifold %d open %d winding %d" % (DST, len(me.vertices), nm, op, wn))
src.hide_set(True); dup.hide_set(False)
for nm_ in ["_TMP_V5_PlushNose_BackSmooth", "V5_GlueKey12", "V5_GlueKey13"]: bpy.data.objects[nm_].hide_set(False)
print("NOT SAVED")
