# Analyse self-intersections of _CUT_EyeR_Join (world coords): clusters, location, distance to failure markers.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects['_CUT_EyeR_Join']; M = o.matrix_world
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized(); B1 = Vector((0.919, 0.395, 0)).normalized(); B2 = AX.cross(B1)
def pol(p):
    y = p - C0; return math.degrees(math.atan2(y.dot(B2), y.dot(B1))), math.hypot(y.dot(B1), y.dot(B2)), y.dot(AX)
vs = [M @ v.co for v in o.data.vertices]; fl = [tuple(p.vertices) for p in o.data.polygons]
T = BVHTree.FromPolygons(vs, fl); pr = [(i, j) for i, j in T.overlap(T) if i < j and not set(fl[i]) & set(fl[j])]
fs = sorted(set(x for p in pr for x in p))
# cluster faces by shared verts / pairs
par = {f: f for f in fs}
def fd(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for i, j in pr: par[fd(i)] = fd(j)
vf = {}
for f in fs:
    for v in fl[f]: vf.setdefault(v, []).append(f)
for v, l in vf.items():
    for f in l[1:]: par[fd(f)] = fd(l[0])
cl = {}
for f in fs: cl.setdefault(fd(f), []).append(f)
mk = [o2.location.copy() for o2 in bpy.data.objects if o2.name.startswith('_FAIL_EyeRCut_')]
ar = [o.data.polygons[f].area * (M.to_scale()[0] ** 2) for f in fs]
print('pairs', len(pr), 'faces', len(fs), 'clusters', len(cl), 'face area (world mm2) p50 %.5f max %.4f' % (np.median(ar), max(ar)))
for k, (r, l) in enumerate(sorted(cl.items(), key=lambda x: -len(x[1]))):
    c = sum((sum((vs[v] for v in fl[f]), Vector()) / len(fl[f]) for f in l), Vector()) / len(l)
    dm = min(((c - m).length for m in mk), default=99)
    nrm = [(M.to_3x3() @ o.data.polygons[f].normal).normalized() for f in l]
    print('cluster %2d faces %3d at th %6.1f r %5.2f h %5.2f | nearest fail marker %.2f mm | normal.ax range %.2f..%.2f' % (k, len(l), *pol(c), dm, min(n.dot(AX) for n in nrm), max(n.dot(AX) for n in nrm)))
