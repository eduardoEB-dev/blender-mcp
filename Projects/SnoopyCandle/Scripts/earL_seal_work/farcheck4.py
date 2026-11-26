# READ-ONLY: removed dup verts classified by ray-parity inside test vs cutter; outside ones must lie on result surface
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
R = bpy.data.meshes['_TMP_TRY_cut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; K = bpy.data.objects['_TMP_CUT_EarL']
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
TR = BVHTree.FromPolygons([v.co for v in R.vertices], [tuple(p.vertices) for p in R.polygons])
def inside(p):
    votes = 0
    for d in (Vector((0.31, 0.77, 0.56)).normalized(), Vector((-0.6, 0.2, -0.77)).normalized(), Vector((0.1, -0.9, 0.42)).normalized()):
        n = 0; o = p.copy()
        for k in range(200):
            h = TK.ray_cast(o, d, 1000)
            if h[0] is None: break
            n += 1; o = h[0] + d * 2e-3
        votes += n % 2
    return votes >= 2
kd = KDTree(len(R.vertices))
for v in R.vertices: kd.insert(v.co, v.index)
kd.balance()
ins = 0; surf = 0; bad = []
for v in D.vertices:
    if kd.find(v.co)[2] <= 1e-5: continue
    d = TK.find_nearest(v.co, 100)[3]
    if d is not None and d < 1e-3: surf += 1; continue
    if inside(v.co): ins += 1; continue
    r = TR.find_nearest(v.co, 1.0)[3]
    if r is None or r > 1e-4: bad.append((99 if r is None else round(r, 5), tuple(round(x, 3) for x in v.co)))
print('removed verts: inside cutter %d, on cutter surface %d, outside & NOT on result surface %d' % (ins, surf, len(bad)))
for b in sorted(bad, reverse=True)[:10]: print('  ', b)
