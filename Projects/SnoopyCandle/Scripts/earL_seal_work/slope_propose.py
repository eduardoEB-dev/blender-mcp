# Display-only proposal: sloped exterior skin below the raised lip. Seeds = user's selected faces (dup, edit mode). Grow through faces that are
# defective (vertex residual > THR, or min angle < 10 deg, or vertex valence > 12, or n-gon) and face like the seeds (n.ns > 0.3), within RMAX;
# boundaries: seat plane z=ZP, flat top z>=ZT, step wall (normal ~NW, planar), lip crease chain verts, eye (<1.5 mm). + 1 ring sound skin.
# Overlay _TMP_EarL_SlopeProposal (orange) + _TMP_EarL_SlopeBounds (blue: boundary features touched). View NOT changed. Head unchanged.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97; THR = float(globals().get('THR', 0.035)); RMAX = float(globals().get('RMAX', 9.0)); NW = Vector((-0.82, 0.57, 0)).normalized()
crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = D.users_collection[0]
bm = bmesh.from_edit_mesh(D.data); L = bm.verts.layers.int['oid']
seeds = [f for f in bm.faces if f.select]; c0 = sum((f.calc_center_median() for f in seeds), Vector()) / len(seeds)
ns = sum((f.normal * f.calc_area() for f in seeds), Vector()).normalized()
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]
loc = [f for f in bm.faces if (f.calc_center_median() - c0).length < RMAX + 2]
lv = set(v for f in loc for v in f.verts); V = list(lv); idx = {v: i for i, v in enumerate(V)}
X = np.array([tuple(v.co) for v in V]); VN = np.array([tuple(v.normal) for v in V])
from mathutils.kdtree import KDTree
kd = KDTree(len(V))
for i, p in enumerate(X): kd.insert(p, i)
kd.balance(); res = np.zeros(len(V))
for i in range(len(V)):
    n = VN[i]; nb = [j for (_, j, _) in kd.find_range(X[i], 2.0) if VN[j] @ n > 0.5]
    if len(nb) < 8: continue
    t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
    Q = X[nb] - X[i]; x, y, z = Q @ t1, Q @ t2, Q @ n
    c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); res[i] = abs(c[0])
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
def bound(f):
    c = f.calc_center_median()
    if all(abs(v.co.z - ZP) < 1e-4 for v in f.verts): return 'seat plane'
    if all(v.co.z >= ZT for v in f.verts): return 'flat top'
    if abs(f.normal.dot(NW)) > 0.995: return 'step wall'
    if any(t.find_nearest(c, 1.5)[0] is not None for t in TEy): return 'eye rim'
    return None
def defect(f):
    return (len(f.verts) > 3 or minang(f) < 10 or max(len(v.link_edges) for v in f.verts) > 12 or max(res[idx[v]] for v in f.verts) > THR)
Z = set(); st = [f for f in seeds if not bound(f)]; Z |= set(st); stops = {}
while st:
    f = st.pop()
    for e in f.edges:
        if e.verts[0][L] in crest and e.verts[1][L] in crest and len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20: stops['lip crease'] = stops.get('lip crease', 0) + 1; continue
        for g in e.link_faces:
            if g in Z or (g.calc_center_median() - c0).length > RMAX: continue
            b = bound(g)
            if b: stops[b] = stops.get(b, 0) + 1; continue
            if g.normal.dot(ns) > float(globals().get('NDOT', 0.0)) and defect(g): Z.add(g); st.append(g)
core = set(Z)
for f in list(core):
    for v in f.verts:
        for g in v.link_faces:
            if g not in Z and not bound(g) and (g.calc_center_median() - c0).length < RMAX + 1 and not all(x[L] in crest for x in g.verts): Z.add(g)
P = np.array([tuple(f.calc_center_median()) for f in Z])
print('seeds %d (centre %s, normal %s); PROPOSED patch: defect faces %d + sound ring -> %d faces, area %.1f mm2' % (len(seeds), tuple(round(x, 2) for x in c0), tuple(round(x, 2) for x in ns), len(core), len(Z), sum(f.calc_area() for f in Z)))
print('   world bb %s %s; growth stopped at %s' % (P.min(0).round(2), P.max(0).round(2), stops))
rz = [res[idx[v]] for f in core for v in f.verts]; print('   defect faces: n-gons %d, min angle<10 %d, hub valence>12 %d, residual p95 %.3f max %.3f' % (sum(1 for f in core if len(f.verts) > 3), sum(1 for f in core if minang(f) < 10), sum(1 for f in core if max(len(v.link_edges) for v in f.verts) > 12), np.percentile(rz, 95), max(rz)))
bf = set(g for f in Z for v in f.verts for g in v.link_faces if bound(g)); kinds = {}
for g in bf: kinds[bound(g)] = kinds.get(bound(g), 0) + 1
print('   boundary features touching patch:', kinds)
pickle.dump(dict(oids=sorted(set(v[L] for f in Z for v in f.verts)), faces=[sorted(v[L] for v in f.verts) for f in Z], c0=tuple(c0), ns=tuple(ns)), open(SD + 'slope.pkl', 'wb'))
def show(name, faces, col, off):
    b2 = bmesh.new(); vm = {}
    for f in faces:
        vs = []
        for v in f.verts:
            if v not in vm: vm[v] = b2.verts.new(v.co + v.normal * off)
            vs.append(vm[v])
        try: b2.faces.new(vs)
        except ValueError: pass
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.diffuse_color = col; me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
    if o.name not in coll.objects: coll.objects.link(o)
    o.hide_set(False)
show('_TMP_EarL_SlopeProposal', Z, (1.0, 0.45, 0.05, 1), 0.02); show('_TMP_EarL_SlopeBounds', bf, (0.1, 0.35, 1.0, 1), 0.01)
