# READ-ONLY: distance of every removed-but-outside-cutter vert to the trial result surface (shape change check)
import bpy
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
R = bpy.data.meshes['_TMP_TRY_cut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; K = bpy.data.objects['_TMP_CUT_EarL']
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
TR = BVHTree.FromPolygons([v.co for v in R.vertices], [tuple(p.vertices) for p in R.polygons])
kd = KDTree(len(R.vertices))
for v in R.vertices: kd.insert(v.co, v.index)
kd.balance()
ds = []
for v in D.vertices:
    if kd.find(v.co)[2] <= 1e-5: continue
    co, n, i, d = TK.find_nearest(v.co, 100)
    if d < 0.01 or (v.co - co).dot(n) < 0: continue
    r_ = TR.find_nearest(v.co, 10)[3]; ds.append((99.0 if r_ is None else r_, tuple(round(x, 3) for x in v.co)))
ds.sort(reverse=True)
print('outside-cutter removed verts %d; dist to result surface max %.6f, >1e-4: %d, >1e-3: %d' % (len(ds), ds[0][0], sum(1 for d in ds if d[0] > 1e-4), sum(1 for d in ds if d[0] > 1e-3)))
for d in ds[:8]: print('   %.6f' % d[0], d[1])
# reverse: result verts not on dup surface and not on cutter surface (new geometry outside the cut)
TD = BVHTree.FromPolygons([v.co for v in D.vertices], [tuple(p.vertices) for p in D.polygons])
fd = lambda T, p: (lambda r: 99.0 if r is None else r)(T.find_nearest(p, 10)[3])
bad = [(round(fd(TD, v.co), 5), tuple(round(x, 2) for x in v.co)) for v in R.vertices if fd(TD, v.co) > 1e-4 and fd(TK, v.co) > 1e-4]
print('result verts off both input surfaces (>1e-4): %d' % len(bad), sorted(bad, reverse=True)[:6])
