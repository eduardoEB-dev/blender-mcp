# READ-ONLY diag for lipslope_propose: inner loops, hat-overlap locations, hub positions in curve frame.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data); L = bm.verts.layers.int['oid']
R = pickle.load(open(SD + 'lipslope_prop.pkl', 'rb'))
by = {}
for v in bm.verts: by.setdefault(v[L], []).append(v)
F = set()
for fo in R['faces']:
    vs = [by[o][0] for o in fo]
    c = set(vs[0].link_faces)
    for x in vs[1:]: c &= set(x.link_faces)
    F |= c
P = np.load(SD + 'curve_new.npy'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
kd = KDTree(len(P))
for i, p in enumerate(P): kd.insert(p, i)
kd.balance()
BE = [e for f in F for e in f.edges if sum(1 for g in e.link_faces if g in F) == 1]
adj = {}
for e in BE:
    a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
seen = set(); loops = []
for v0 in adj:
    if v0 in seen: continue
    lp = [v0]; seen.add(v0); st = [v0]
    while st:
        x = st.pop()
        for w in adj[x]:
            if w not in seen: seen.add(w); st.append(w); lp.append(w)
    loops.append(lp)
onp = lambda v: abs(v.co.z - ZP) < 1e-4
for lp in sorted(loops, key=len):
    X = np.array([tuple(v.co) for v in lp]); kinds = {}
    for v in lp: k = 'seat' if onp(v) else 'flattop' if v.co.z >= ZT else 'skin'; kinds[k] = kinds.get(k, 0) + 1
    print('loop n%d centre %s span %.2f kinds %s' % (len(lp), X.mean(0).round(2), np.linalg.norm(X.max(0) - X.min(0)), kinds))
h = bpy.data.objects['_TMP_Hat_GreenCurve']
T = BVHTree.FromPolygons([v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons])
PV = set(v for f in F for v in f.verts); ins = []
for v in PV:
    q = T.find_nearest(v.co, 3.0)
    if q[0] is not None and (v.co - q[0]).dot(q[1]) < -1e-4: ins.append((round(q[3], 3), tuple(round(c, 2) for c in v.co), round(kd.find(v.co)[2], 2), v[L]))
print('hat-inside verts (depth, co, dist-to-curve, oid):'); [print('  ', x) for x in sorted(ins, reverse=True)]
# depth to hat for all patch verts outside: clearance histogram by region
cl = []
for v in PV:
    q = T.find_nearest(v.co, 3.0)
    if q[0] is not None: cl.append(((v.co - q[0]).dot(q[1]), v.co.x))
cl = np.array(cl); print('patch verts within 3mm of hat: %d; signed clearance min %.3f p5 %.3f' % (len(cl), cl[:, 0].min(), np.percentile(cl[:, 0], 5)))
# hubs in curve frame
for v in sorted([v for v in PV if len(v.link_edges) > 10], key=lambda v: -len(v.link_edges)):
    _, i, d = kd.find(v.co); print('  hub val %2d at %s  nearest curve idx %3d (s=%.2f) dist %.2f  z-ZT %.2f' % (len(v.link_edges), tuple(round(c, 2) for c in v.co), i, s[i], d, v.co.z - ZT))
bm.free()
