# READ-ONLY: real self-crossings in V5_PlushEarL (local mesh) and in the cutter
import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
def real(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table()
    T = BVHTree.FromBMesh(bm); out = []
    for i, j in T.overlap(T):
        if i >= j: continue
        fi, fj = bm.faces[i], bm.faces[j]
        if set(fi.verts) & set(fj.verts): continue
        hit = False
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
            for k in range(3):
                a, b = va[k], va[(k + 1) % 3]; d = b - a; L = d.length
                if L < 1e-9: continue
                p = intersect_ray_tri(tb[0], tb[1], tb[2], d / L, a, True)
                if p is not None and 1e-6 < (p - a).length < L - 1e-6 and min((p - q).length for q in tb) > 1e-5: hit = True; break
            if hit: break
        if hit: out.append(fi.calc_center_median().copy())
    bm.free(); return out
for n in ['V5_PlushEarL', '_TMP_CUT_EarL']:
    o = bpy.data.objects[n]; r = real(o.data); M = o.matrix_world.copy()
    if n == 'V5_PlushEarL': M.translation.x = 220
    pts = [M @ p for p in r]
    print(n, 'real crossing pairs', len(r), 'seated bbox', (tuple(round(min(p[i] for p in pts), 1) for i in range(3)), tuple(round(max(p[i] for p in pts), 1) for i in range(3))) if pts else '')
