# READ-ONLY: boundary hubs of lipslope_prop.pkl patch (+ what protected faces pin them) and hat-overlap depth histogram (hat seated = identity).
import bpy, bmesh, numpy as np, pickle
from mathutils.bvhtree import BVHTree
SD = 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data); L = bm.verts.layers.int['oid']
R = pickle.load(open(SD + 'lipslope_prop.pkl', 'rb')); by = {}
for v in bm.verts: by.setdefault(v[L], v)
F = set()
for fo in R['faces']:
    vs = [by[o] for o in fo]; c = set(vs[0].link_faces)
    for x in vs[1:]: c &= set(x.link_faces)
    F |= c
BV = set(by[o] for o in R['bverts'])
for v in sorted(BV, key=lambda v: -len(v.link_edges)):
    if len(v.link_edges) <= 10: break
    out = [g for g in v.link_faces if g not in F]
    k = {}
    for g in out:
        t = 'seat' if all(abs(x.co.z - ZP) < 1e-4 for x in g.verts) else 'flattop' if all(x.co.z >= ZT for x in g.verts) else 'skin'; k[t] = k.get(t, 0) + 1
    print('boundary hub val %2d %s  in-patch faces %d, outside %s' % (len(v.link_edges), tuple(round(c, 2) for c in v.co), len(v.link_faces) - len(out), k))
h = bpy.data.objects['_TMP_Hat_GreenCurve']
T = BVHTree.FromPolygons([v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons])
dep = []
for v in set(x for f in F for x in f.verts):
    q = T.find_nearest(v.co, 3.0)
    if q[0] is not None and (v.co - q[0]).dot(q[1]) < -1e-4: dep.append((q[3], v.co.x, v.co.z))
dep = np.array(dep)
print('hat-inside patch verts %d; depth bins <=0.12: %d, 0.12-0.5: %d, >0.5: %d; deep (>0.5) x range %.2f-%.2f z %.2f-%.2f' % (len(dep), (dep[:, 0] <= 0.12).sum(), ((dep[:, 0] > 0.12) & (dep[:, 0] <= 0.5)).sum(), (dep[:, 0] > 0.5).sum(), *(lambda d: (d[:, 1].min(), d[:, 1].max(), d[:, 2].min(), d[:, 2].max()))(dep[dep[:, 0] > 0.5])))
bm.free()
