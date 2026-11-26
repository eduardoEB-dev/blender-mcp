# READ-ONLY: self-overlap pairs source vs sealed near socket; which involve new patch faces; hat-penetrating new verts
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb'))
c0 = Vector((406, -22, 230))
NPs = set(tuple(np.round(p, 4)) for p in P['NP'])
for n in ['_TMP_Head_V5SmoothEyes_NoseRelief', '_TMP_Head_V5_EarLSealed']:
    o = bpy.data.objects[n]; M = o.matrix_world; V = [M @ v.co for v in o.data.vertices]; pl = o.data.polygons
    T = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in pl])
    isnew = np.array([tuple(np.round(np.array(v), 4)) in NPs for v in V])
    bad = [(i, j) for i, j in T.overlap(T) if i < j and not (set(pl[i].vertices) & set(pl[j].vertices)) and (pl[i].center - c0).length < 60]
    nn = [(i, j) for i, j in bad if isnew[list(pl[i].vertices)].any() or isnew[list(pl[j].vertices)].any()]
    print(n, 'pairs', len(bad), 'involving new verts', len(nn))
    for i, j in nn[:12]: print('   ', tuple(round(x, 2) for x in pl[i].center), tuple(round(x, 2) for x in pl[j].center))
    if n.endswith('Sealed'):
        g = bpy.data.objects['_TMP_Hat_GreenCurve']; Vg = [g.matrix_world @ v.co for v in g.data.vertices]
        Tg = BVHTree.FromPolygons(Vg, [tuple(p.vertices) for p in g.data.polygons])
        for k, v in enumerate(V):
            if (v - c0).length > 70: continue
            co, nr, fi, d = Tg.find_nearest(v, 0.5)
            if co is not None and (v - co).dot(nr) < -1e-4: print('  inside GreenCurve:', tuple(round(x, 3) for x in v), 'new' if isnew[k] else 'old', 'depth %.4f' % d)
