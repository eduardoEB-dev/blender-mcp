# Live Blender: local cleanup of remaining self-crossings on _TMP_CUT_EarL_v5: collapse short edges (< LMIN) of faces in/around crossing pairs,
# iterate; report crossings, manifold, seat, max vertex move; crop cap (x=383) clear of sealed head. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); HS = 322.369; LMIN = float(globals().get('LMIN', 0.04))
C = bpy.data.objects['_TMP_CUT_EarL_v5']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']
def cross(bm):
    bm.faces.ensure_lookup_table(); T = BVHTree.FromBMesh(bm); out = []
    for i, j in T.overlap(T):
        if i >= j: continue
        fi, fj = bm.faces[i], bm.faces[j]
        if set(fi.verts) & set(fj.verts): continue
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]; hit = False
            for k in range(3):
                a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
                if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
            if hit: out.append((fi, fj)); break
    return out
bm = bmesh.new(); bm.from_mesh(C.data)
X0 = {v: v.co.copy() for v in bm.verts}
for rnd in range(8):
    xs = cross(bm); print('round %d crossings %d' % (rnd, len(xs)))
    if not xs: break
    reg = set(v for a, b in xs for f in (a, b) for v in f.verts)
    reg |= set(w for v in list(reg) for e in v.link_edges for w in [e.other_vert(v)])
    es = [e for e in bm.edges if e.verts[0] in reg and e.verts[1] in reg and e.calc_length() < LMIN * (1 + rnd * 0.5)
          and abs(e.verts[0].co.dot(N0) - HS) > 1e-3 and abs(e.verts[1].co.dot(N0) - HS) > 1e-3]
    if es: bmesh.ops.collapse(bm, edges=es, uvs=False)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=[e for e in bm.edges if e.verts[0] in reg or e.verts[1] in reg if e.is_valid])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
mvs = [(v.co - X0[v]).length for v in bm.verts if v in X0]
lv = {}
for f in bm.faces:
    if f.normal.dot(N0) > 0.995: h = round(f.calc_center_median().dot(N0), 4); lv[h] = lv.get(h, 0) + f.calc_area()
print('CUTTER v5 cleaned: faces %d nonmanifold %d open %d winding %d | crossings %d | max vert move %.4f | seat %s' % (len(bm.faces), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), len(cross(bm)), max(mvs), {k: round(v, 1) for k, v in lv.items() if v > 1}))
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
capf = [f for f in bm.faces if abs(f.calc_center_median().x - 383.0) < 1e-3]
hits = sum(1 for f in capf for v in f.verts if TH.find_nearest(v.co, 0.3)[0] is not None)
print('crop cap x=383: faces %d, cap verts within 0.3 mm of sealed head %d; sealed head min x in cap y/z range: %.2f' % (len(capf), hits, min(v.co.x for v in H.data.vertices if -56 < v.co.y < 4 and 183 < v.co.z < 261)))
bm.to_mesh(C.data); C.data.update(); bm.free()
