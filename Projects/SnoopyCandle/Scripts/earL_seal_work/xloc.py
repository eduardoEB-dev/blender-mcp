# READ-ONLY: locate real crossings near socket on current dup vs pre-crease
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
def cross(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.faces.ensure_lookup_table(); Tb = BVHTree.FromBMesh(bm); out = []
    for i, j in Tb.overlap(Tb):
        if i >= j: continue
        fi, fj = bm.faces[i], bm.faces[j]
        if (fi.calc_center_median() - Vector((404, -22, 235))).length > 45 or set(fi.verts) & set(fj.verts): continue
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]; hit = False
            for k in range(3):
                a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
                if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
            if hit: out.append(tuple(round(x, 2) for x in fi.calc_center_median())); break
    bm.free(); return out
print('pre-crease', cross(bpy.data.meshes['_TMP_Head_V5_EarLSealed_precrease'])); print('current   ', cross(bpy.data.objects['_TMP_Head_V5_EarLSealed'].data))
