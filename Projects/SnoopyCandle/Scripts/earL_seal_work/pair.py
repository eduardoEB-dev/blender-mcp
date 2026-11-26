# READ-ONLY: inspect crossing face pairs at back mouth: source (precut dup / cutter), normals, gap
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; K = bpy.data.objects['_TMP_CUT_EarL']; P = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
TP = BVHTree.FromPolygons([v.co for v in P.vertices], [tuple(p.vertices) for p in P.polygons])
bm = bmesh.new(); bm.from_mesh(D.data); bm.faces.ensure_lookup_table()
T = BVHTree.FromBMesh(bm)
def src(f):
    c = f.calc_center_median(); dk = TK.find_nearest(c, 1)[3]; dp = TP.find_nearest(c, 1)[3]
    return 'cutter' if (dk is not None and dk < 1e-4) else ('precut' if (dp is not None and dp < 1e-4) else 'NEW?')
for tgt in [Vector((395.36, 1.45, 224.04)), Vector((390.52, -0.47, 223.32))]:
    fi = min((f for f in bm.faces if (f.calc_center_median() - tgt).length < 0.3), key=lambda f: (f.calc_center_median() - tgt).length)
    print('FACE', tuple(round(x, 3) for x in fi.calc_center_median()), src(fi), 'n', tuple(round(x, 3) for x in fi.normal), 'area %.4f' % fi.calc_area())
    T1 = BVHTree.FromPolygons([v.co for v in fi.verts], [tuple(range(len(fi.verts)))])
    for i, j in T1.overlap(T):
        fj = bm.faces[j]
        if set(fi.verts) & set(fj.verts): continue
        print('   crosses', tuple(round(x, 3) for x in fj.calc_center_median()), src(fj), 'n', tuple(round(x, 3) for x in fj.normal), 'area %.4f' % fj.calc_area())
bm.free()
