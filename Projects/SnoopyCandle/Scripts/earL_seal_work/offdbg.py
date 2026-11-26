# READ-ONLY: why the wall offset did not show: cutter (exact) verts near orig gap>0.1 wall spots - count, normal direction vs ear normal
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); ZP = 259.62; HS = 322.369
K = bpy.data.objects['_TMP_CUT_EarL']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; E = bpy.data.objects['V5_PlushEarL']
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
sock = np.load(SD + 's0.npz')['sock']
spots = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is not None and (c - h[0]).dot(h[1]) > 0.1: spots.append((c, h[0], h[1], p.normal.copy()))
bm = bmesh.new(); bm.from_mesh(K.data); bm.transform(K.matrix_world); bm.normal_update()
kd = KDTree(len(bm.verts))
for v in bm.verts: kd.insert(v.co, v.index)
kd.balance(); bm.verts.ensure_lookup_table()
dist = []; dots = []; fx = 0
for c, hp, hn, pn in spots:
    co, i, d = kd.find(hp); dist.append(d); v = bm.verts[i]
    dots.append(v.normal.dot(hn)); fx += (v.co.dot(N0) >= HS - 0.01 or v.co.z > ZP)
print('spots %d: nearest cutter vert to the ear point: dist p50 %.3f p95 %.3f; vertex normal . ear face normal p5 %.2f p50 %.2f; of which fixed %d' % (len(spots), np.median(dist), np.percentile(dist, 95), np.percentile(dots, 5), np.median(dots), fx))
P = np.array([tuple(s[0]) for s in spots]); print('spots bb', P.min(0).round(1), P.max(0).round(1), '| head wall normal . ear normal p50 %.2f' % np.median([s[3].dot(s[2]) for s in spots]))
# ear faces at spots: big? and how far is the spot area from cutter faces centres
print('ear-face edge length near spots p50 %.2f' % np.median([e.calc_length() for c, hp, hn, pn in spots[:200] for e in bm.verts[kd.find(hp)[1]].link_edges]))
bm.free()
