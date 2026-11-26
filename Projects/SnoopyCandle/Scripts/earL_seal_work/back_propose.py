# Live Blender, display-only: proposed back-junction boundary on recut dup. Faces of old seal patch (not cut wall, not seat plane, not hat
# contact) within the back frame whose verts are faceted (resid > THR), grown to sound skin + 1 ring -> _TMP_EarL_BackProposal (magenta).
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; THR = 0.04; RAD = 2.5
F = pickle.load(open(SD + 'backframe.pkl', 'rb')); C0, nb, eh, ev = F['C0'], F['nb'], F['eh'], F['ev']
R = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = R.users_collection[0]
def T(o, Mx=None):
    Mx = Mx or o.matrix_world; return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TH = T(bpy.data.objects['V5_HatRest']); TG = T(bpy.data.objects['_TMP_Hat_GreenCurve']); TK = T(bpy.data.objects['_TMP_CUT_EarL'])
bm = bmesh.new(); bm.from_mesh(R.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
V = np.array([tuple(v.co) for v in bm.verts]); VN = np.array([tuple(v.normal) for v in bm.verts])
uv = lambda p: ((np.asarray(p) - C0) @ eh, (np.asarray(p) - C0) @ ev)
win = lambda p: (lambda u, v: -9 <= u <= 3 and -16 <= v <= 7)(*uv(p))
loc = [f for f in bm.faces if win(f.calc_center_median())]
lv = sorted(set(v.index for f in loc for v in f.verts)); kd = KDTree(len(lv))
for i in lv: kd.insert(V[i], i)
kd.balance(); res = {}
for i in lv:
    p = V[i]; n = VN[i]; nbrs = [j for (_, j, _) in kd.find_range(p, RAD) if VN[j] @ n > 0.5]
    if len(nbrs) < 8: res[i] = 0; continue
    t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
    Q = V[nbrs] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
    c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); res[i] = abs(c[0])
def prot(f):
    c = f.calc_center_median()
    if all(abs(v.co.z - ZP) < 1e-4 for v in f.verts): return 'plane'
    if all(TK.find_nearest(v.co, 0.002)[0] is not None for v in f.verts): return 'wall'
    if TH.find_nearest(c, 0.05)[0] is not None or TG.find_nearest(c, 0.05)[0] is not None: return 'hat'
    return None
P = {f.index: prot(f) for f in loc}
rough = lambda f: max(res.get(v.index, 0) for v in f.verts) > THR
Z = set(f.index for f in loc if not P[f.index] and rough(f) and any(P.get(g.index) == 'wall' for v in f.verts for g in v.link_faces))
st = list(Z)
while st:
    f = bm.faces[st.pop()]
    for e in f.edges:
        for g in e.link_faces:
            if g.index in P and g.index not in Z and not P[g.index] and rough(g): Z.add(g.index); st.append(g.index)
for i in list(Z):
    for v in bm.faces[i].verts:
        for g in v.link_faces:
            if g.index in P and not P[g.index]: Z.add(g.index)
pts = np.array([tuple(bm.faces[i].calc_center_median()) for i in Z])
print('BACK proposal faces %d area %.1f mm2 world bb %s %s' % (len(Z), sum(bm.faces[i].calc_area() for i in Z), pts.min(0).round(2), pts.max(0).round(2)))
zv = [res[v.index] for i in Z for v in bm.faces[i].verts]; print('resid p50 %.3f p95 %.3f max %.3f' % (np.median(zv), np.percentile(zv, 95), max(zv)))
U_ = np.array([uv(p) for p in pts]); order = np.argsort(U_[:, 1])
for q in [0, 0.25, 0.5, 0.75, 1.0]:
    j = order[min(len(order) - 1, int(q * (len(order) - 1)))]; print('   landmark %s  (u %.1f v %.1f)' % (pts[j].round(2), U_[j, 0], U_[j, 1]))
corner = [f for f in loc if P[f.index] is None and any(P.get(g.index) == 'wall' for v in f.verts for g in v.link_faces) and any(P.get(g.index) == 'plane' for v in f.verts for g in v.link_faces)]
cc = np.array([tuple(f.calc_center_median()) for f in corner]) if corner else None
print('skin faces touching both cut wall and seat plane (top corner): %d' % len(corner), cc.mean(0).round(2) if cc is not None else '')
b2 = bmesh.new(); vm = {}
for i in Z:
    vs = []
    for v in bm.faces[i].verts:
        if v.index not in vm: vm[v.index] = b2.verts.new(v.co + v.normal * 0.03)
        vs.append(vm[v.index])
    try: b2.faces.new(vs)
    except ValueError: pass
name = '_TMP_EarL_BackProposal'; me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free(); bm.free()
mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.diffuse_color = (0.9, 0.1, 0.8, 1); me.materials.clear(); me.materials.append(mat)
o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
print('display object', name)
