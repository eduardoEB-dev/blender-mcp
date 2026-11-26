# READ-ONLY: classify verts removed by trial cut: inside cutter / on cutter surface / outside (unexpected)
import bpy, bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
R = bpy.data.meshes['_TMP_TRY_cut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; K = bpy.data.objects['_TMP_CUT_EarL']
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
kd = KDTree(len(R.vertices))
for v in R.vertices: kd.insert(v.co, v.index)
kd.balance()
ins = onS = out = 0; outs = []
for v in D.vertices:
    if kd.find(v.co)[2] <= 1e-5: continue
    co, n, i, d = TK.find_nearest(v.co, 100)
    if d < 0.01: onS += 1
    elif (v.co - co).dot(n) < 0: ins += 1
    else: out += 1; outs.append((tuple(round(x, 3) for x in v.co), round(d, 3)))
print('removed verts: inside cutter %d, within 0.01 of cutter surface %d, OUTSIDE cutter %d' % (ins, onS, out))
for o in outs[:12]: print('   outside', o)
# the far verts: neighbourhood in dup
bm = bmesh.new(); bm.from_mesh(D); bm.verts.ensure_lookup_table()
for p in [Vector((492.25, -49.53, 236.9)), Vector((491.12, -51.47, 234.03))]:
    v = min(bm.verts, key=lambda x: (x.co - p).length)
    print('far vert', tuple(round(x, 4) for x in v.co), 'edges', [round(e.calc_length(), 5) for e in v.link_edges][:8], 'face areas', [round(f.calc_area(), 6) for f in v.link_faces][:8])
bm.free()
