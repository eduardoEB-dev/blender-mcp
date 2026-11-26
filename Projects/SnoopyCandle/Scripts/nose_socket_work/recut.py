# Local nose socket recut on dup of _NoseSealed. Cutters: approved nose hull (pocket openings capped) + original head key pockets (from _REF_NoseSocket_KeyPockets).
# Closed local section (faces < RL mm) + fan cap to apex deep in head -> Exact Difference -> cap removed -> welded on unmoved boundary. NEVER saves.
# Globals: RL, APEX, LIFT (mm pocket boxes extend toward nose past seat plane)
import bpy, bmesh, numpy as np, math
from mathutils import Vector
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
SRC = "_TMP_Head_V5SmoothEyes_NoseSealed"; DST = "_TMP_Head_V5SmoothEyes_NoseRecut"; NOSE = "_TMP_V5_PlushNose_BackSmooth"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
nV = Vector(n)
def kill(name):
    o = bpy.data.objects.get(name)
    if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
src = bpy.data.objects[SRC]; assert src.matrix_world == src.matrix_world.Identity(4)
coll = src.users_collection[0]
# ---- cutter 1: nose hull (world coords)
N = bpy.data.objects[NOSE]
bn = bmesh.new(); bn.from_mesh(N.data); bn.transform(N.matrix_world)
KB = []
for kn in ["V5_GlueKey12", "V5_GlueKey13"]:
    KQ = np.array([fr(bpy.data.objects[kn].matrix_world @ v.co) for v in bpy.data.objects[kn].data.vertices])
    KB.append((KQ[:, 0].min() - 0.8, KQ[:, 0].max() + 0.8, KQ[:, 1].min() - 0.8, KQ[:, 1].max() + 0.8))
def inK(c): return any(a < c[0] < b and e < c[1] < d for a, b, e, d in KB)
pf = [f for f in bn.faces if all(inK(fr(v.co)) for v in f.verts) and any(fr(v.co)[2] < -1e-3 for v in f.verts)]
bmesh.ops.delete(bn, geom=pf, context='FACES')
hb = [e for e in bn.edges if e.is_boundary]
bmesh.ops.holes_fill(bn, edges=hb, sides=0)
bmesh.ops.triangulate(bn, faces=[f for f in bn.faces if len(f.verts) > 3])
bmesh.ops.recalc_face_normals(bn, faces=bn.faces[:])
print("nose hull: removed pocket faces %d, open %d, nonmanifold %d, vol %.1f (nose %.1f)" % (len(pf), sum(e.is_boundary for e in bn.edges), sum(not e.is_manifold for e in bn.edges), bn.calc_volume(signed=True), 7082.69))
kill("_CUT_NoseHull"); me = bpy.data.meshes.new("_CUT_NoseHull"); bn.to_mesh(me); bn.free()
cutA = bpy.data.objects.new("_CUT_NoseHull", me); coll.objects.link(cutA)
# ---- cutter 2: original head key pockets, extruded LIFT toward nose and capped
R = bpy.data.objects["_REF_NoseSocket_KeyPockets"]
bk = bmesh.new(); bk.from_mesh(R.data); bk.transform(R.matrix_world)
zs = np.array([fr(v.co)[2] for v in bk.verts]); print("ref pockets: verts %d z %.3f..%.3f open edges %d" % (len(bk.verts), zs.min(), zs.max(), sum(e.is_boundary for e in bk.edges)))
rim = [e for e in bk.edges if e.is_boundary]
rv = {v for e in rim for v in e.verts}
for v in rv: v.co -= nV * LIFT          # straight vertical walls continued past seat plane (no edge ring on the plane)
bmesh.ops.holes_fill(bk, edges=[e for e in bk.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bk, faces=[f for f in bk.faces if len(f.verts) > 3])
bmesh.ops.recalc_face_normals(bk, faces=bk.faces[:])
print("pocket cutters: open %d nonmanifold %d vol %.2f" % (sum(e.is_boundary for e in bk.edges), sum(not e.is_manifold for e in bk.edges), bk.calc_volume(signed=True)))
kill("_CUT_NoseKeyPockets"); me = bpy.data.meshes.new("_CUT_NoseKeyPockets"); bk.to_mesh(me); bk.free()
cutB = bpy.data.objects.new("_CUT_NoseKeyPockets", me); coll.objects.link(cutB)
for c in (cutA, cutB): c.display_type = 'WIRE'
# ---- local closed section
bm = bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table()
C3 = Vector(cen)
L = [f for f in bm.faces if all((v.co - C3).length < RL for v in f.verts)]
Ls = set(L)
be = [e for f in L for e in f.edges if sum(1 for g in e.link_faces if g in Ls) == 1]
nxt = {}
bad = 0
for e in be:
    f = [g for g in e.link_faces if g in Ls][0]
    # direction of edge as used in face f
    lv = list(f.verts); i = lv.index(e.verts[0]); a, b = (e.verts[0], e.verts[1]) if lv[(i + 1) % len(lv)] is e.verts[1] else (e.verts[1], e.verts[0])
    if a in nxt: bad += 1
    nxt[a] = b
loops = []; used = set()
for a in list(nxt):
    if a in used: continue
    lp = [a]; used.add(a); c = nxt[a]
    while c is not a: lp.append(c); used.add(c); c = nxt[c]
    loops.append(lp)
print("local faces %d, boundary loops %s, pinch %d" % (len(L), [len(l) for l in loops], bad))
assert len(loops) == 1 and bad == 0
apex = C3 + nV * APEX
# section mesh
sv = list({v for f in L for v in f.verts}); ix = {v: i for i, v in enumerate(sv)}
SV = [tuple(v.co) for v in sv] + [tuple(apex)]; ia = len(sv)
SF = [[ix[v] for v in f.verts] for f in L] + [[ix[lp[(k + 1) % len(lp)]], ix[lp[k]], ia] for lp in loops for k in range(len(lp))]
kill("_tmp_sec"); meS = bpy.data.meshes.new("_tmp_sec"); meS.from_pydata(SV, [], SF); meS.update()
oS = bpy.data.objects.new("_tmp_sec", meS); coll.objects.link(oS)
bq = bmesh.new(); bq.from_mesh(meS)
print("closed section: nonmanifold %d open %d vol %.0f" % (sum(not e.is_manifold for e in bq.edges), sum(e.is_boundary for e in bq.edges), bq.calc_volume(signed=True))); bq.free()
# cap clearance from cutters
from mathutils.bvhtree import BVHTree
def wb(o): return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TA, TB = wb(cutA), wb(cutB)
capT = BVHTree.FromPolygons([Vector(p) for p in SV], SF[len(L):])
print("cap crosses cutters:", len(capT.overlap(TA)) + len(capT.overlap(TB)))
bdist = min(min(TA.find_nearest(lp_v.co)[3], TB.find_nearest(lp_v.co)[3]) for lp_v in loops[0])
print("section boundary min distance to cutters %.2f mm" % bdist)
for i, c in enumerate((cutA, cutB)):
    md = oS.modifiers.new("cut%d" % i, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c; md.use_self = False; md.use_hole_tolerant = False
dg = bpy.context.evaluated_depsgraph_get(); meC = bpy.data.meshes.new_from_object(oS.evaluated_get(dg))
bpy.data.objects.remove(oS); bpy.data.meshes.remove(meS)
bc = bmesh.new(); bc.from_mesh(meC); bpy.data.meshes.remove(meC)
print("cut section: verts %d nonmanifold %d open %d" % (len(bc.verts), sum(not e.is_manifold for e in bc.edges), sum(e.is_boundary for e in bc.edges)))
av = [v for v in bc.verts if (v.co - apex).length < 1e-4]; assert len(av) == 1
bmesh.ops.delete(bc, geom=list(av[0].link_faces), context='FACES')
ng = [f for f in bc.faces if len(f.verts) > 3]; print('cut section ngons triangulated:', len(ng), 'max sides', max([len(f.verts) for f in ng] or [0]))
bmesh.ops.triangulate(bc, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')
for v in [v for v in bc.verts if not v.link_faces]: bc.verts.remove(v)
# boundary verts must be original loop verts
from mathutils.kdtree import KDTree
kd = KDTree(len(loops[0]))
for i, v in enumerate(loops[0]): kd.insert(v.co, i)
kd.balance()
bv = [v for v in bc.verts if v.is_boundary]
print("section boundary verts %d (loop %d) max dev %.2e" % (len(bv), len(loops[0]), max(kd.find(v.co)[2] for v in bv)))
# rest + weld
bmesh.ops.delete(bm, geom=L, context='FACES')
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
tmp = bpy.data.meshes.new("_tmp_cut"); bc.to_mesh(tmp); bc.free()
bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
bnd = [v for v in bm.verts if v.is_boundary]
bmesh.ops.remove_doubles(bm, verts=bnd, dist=1e-6)
bm.normal_update()
# ---- local cleanup (cut section only, < CLR mm): degenerate dissolve + coplanar sliver flips (EyeR fixcut style), revert on topology damage
def qf(f):
    a = f.calc_area(); L_ = max(e.calc_length() for e in f.edges); return 4 * a / (math.sqrt(3) * L_ * L_) if L_ > 0 else 0
def tq(p, r, s_):
    ar = ((r - p).cross(s_ - p)).length / 2; L_ = max((r - p).length, (s_ - r).length, (p - s_).length); return 4 * ar / (math.sqrt(3) * L_ * L_) if L_ > 0 else 0
def isl(v): return (v.co - C3).length < CLR
def lstats(tag):
    bm.normal_update(); LF_ = [f for f in bm.faces if all(isl(v) for v in f.verts)]
    print("  %s: slivers q<0.02 %d, degenerate %d, nonmanifold %d" % (tag, sum(qf(f) < 0.02 for f in LF_), sum(f.calc_area() < 1e-6 for f in LF_), sum(not e.is_manifold for e in bm.edges)))
lstats("cleanup start")
bk_ = bm.copy()
DV = list({v for f in bm.faces if all(isl(v) for v in f.verts) and f.calc_area() < 1e-6 for v in f.verts})
DV = list({x for v in DV for e in v.link_edges for x in e.verts if e.calc_length() < MERGE})
bmesh.ops.remove_doubles(bm, verts=DV, dist=MERGE)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.is_valid and f.calc_area() < 1e-9 and all(isl(v) for v in f.verts)], context='FACES_ONLY')
print("  merged cluster verts", len(DV))
if sum(not e.is_manifold for e in bm.edges) or sum(e.is_boundary for e in bm.edges): bm.free(); bm = bk_; print("  degenerate dissolve reverted")
else: bk_.free()
lstats("after degenerate")
for it in range(6):
    nfl = 0
    for e in [e for e in bm.edges if len(e.link_faces) == 2 and isl(e.verts[0])]:
        if not e.is_valid or len(e.link_faces) != 2: continue
        f1, f2 = e.link_faces
        if len(f1.verts) != 3 or len(f2.verts) != 3 or f1.normal.dot(f2.normal) < 0.99999: continue
        q0 = min(qf(f1), qf(f2))
        if q0 >= 0.2: continue
        a, b = e.verts; c = [v for v in f1.verts if v not in (a, b)][0]; d = [v for v in f2.verts if v not in (a, b)][0]
        if c == d or bm.edges.get((c, d)): continue
        if min(tq(c.co, d.co, a.co), tq(d.co, c.co, b.co)) <= q0 * 1.2: continue
        n0 = f1.normal.copy(); ne = bmesh.utils.edge_rotate(e, True)
        if ne is None: continue
        ok = True
        for f in ne.link_faces:
            f.normal_update(); ok &= f.normal.dot(n0) > 0.9999
        if not ok:
            r_ = bmesh.utils.edge_rotate(ne, True)
            for f in (r_.link_faces if r_ else []): f.normal_update()
            continue
        nfl += 1
    if not nfl: break
    print("  flip pass %d: %d" % (it, nfl))
lstats("after flips")
# crossing relax (EyeR fixcut): smooth tangle neighbourhood, keep only improving steps; floor (z=0) + boundary verts fixed
def crossings():
    LF_ = [f for f in bm.faces if all(isl(v) for v in f.verts)]
    LV_ = list({v for f in LF_ for v in f.verts}); ix_ = {v: i for i, v in enumerate(LV_)}
    tr_ = BVHTree.FromPolygons([v.co.copy() for v in LV_], [[ix_[v] for v in f.verts] for f in LF_])
    return [(LF_[i], LF_[j]) for i, j in tr_.overlap(tr_) if i < j and not set(LF_[i].verts) & set(LF_[j].verts)]
best = len(crossings()); print("  crossings before relax", best)
moved = {}
for it in range(16):
    if best == 0: break
    cr = crossings(); reg = {v for a, b in cr for f in (a, b) for v in f.verts}
    for _ in range(1 + it // 4): reg |= {e.other_vert(v) for v in list(reg) for e in v.link_edges}
    reg = {v for v in reg if isl(v) and not v.is_boundary and abs(fr(v.co)[2]) > 1e-4}
    old = {v: v.co.copy() for v in reg}
    for _ in range(2):
        new = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in reg}
        for v, c in new.items(): v.co = v.co * 0.6 + c * 0.4
    k = len(crossings())
    if k < best:
        best = k
        for v, c in old.items(): moved.setdefault(v, c)
        print("  relax iter %d -> crossings %d (region %d)" % (it, k, len(reg)))
    else:
        for v, c in old.items(): v.co = c
print("  relax: verts moved %d, max move %.4f mm" % (len(moved), max([(v.co - c).length for v, c in moved.items()] or [0])))
lstats("after relax")
# push relaxed verts that ended inside the nose back onto the nose hull surface (revert if crossings return)
TH = wb(cutA); pushed = {}
for v in moved:
    h = TH.find_nearest(v.co)
    if h[0] is not None and (v.co - h[0]).dot(h[1]) < 0: pushed[v] = v.co.copy(); v.co = h[0] + h[1] * 1e-5
k = len(crossings())
if k > best:
    for v, c in pushed.items(): v.co = c
    print("  push-out reverted (crossings %d)" % k)
else: print("  pushed out of nose: %d verts, crossings %d" % (len(pushed), k))
nm = sum(not e.is_manifold for e in bm.edges); op = sum(e.is_boundary for e in bm.edges); wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
kill(DST); me = bpy.data.meshes.new(DST); bm.to_mesh(me); bm.free()
me.polygons.foreach_set("use_smooth", [False] * len(me.polygons)); me.update()
for mt in src.data.materials: me.materials.append(mt)
dup = bpy.data.objects.new(DST, me); dup.matrix_world = src.matrix_world.copy(); dup.color = src.color; coll.objects.link(dup)
print("RECUT %s: verts %d faces %d | nonmanifold %d open %d inconsistent winding %d" % (DST, len(me.vertices), len(me.polygons), nm, op, wn))
# visibility: recut + seated nose + keys shown; old heads + cutters hidden
for nm_ in [SRC, "_TMP_Head_V5SmoothEyes_EyesMirrorClean", "_TMP_Head_V5SmoothEyes_UpperFace", "V5_PlushNose", "_CUT_NoseHull", "_CUT_NoseKeyPockets"]:
    o = bpy.data.objects.get(nm_)
    if o: o.hide_set(True)
for nm_ in [DST, NOSE, "V5_GlueKey12", "V5_GlueKey13"]:
    bpy.data.objects[nm_].hide_set(False)
print("NOT SAVED")
