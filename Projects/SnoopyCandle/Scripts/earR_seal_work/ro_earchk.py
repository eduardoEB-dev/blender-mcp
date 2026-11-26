# READ-ONLY: V5_PlushEarR mesh checks at the overlap peaks: self-crossings, folds (dihedral), thin sheets; nothing is modified.
import bpy, bmesh, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
bm = bmesh.new(); bm.from_mesh(E.data); bm.transform(M); bm.normal_update(); bm.faces.ensure_lookup_table()
print('ear faces %d nonmanifold %d open %d winding-inconsistent %d' % (len(bm.faces), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
V = [v.co.copy() for v in bm.verts]; T = [[v.index for v in f.verts] for f in bm.faces]
B = BVHTree.FromPolygons(V, T); real = []
for a, b in B.overlap(B):
    if a >= b or set(T[a]) & set(T[b]): continue
    for A, Bt in ((T[a], T[b]), (T[b], T[a])):
        tv = [V[i] for i in Bt]; hit = None
        for k in range(3):
            s0, s1 = V[A[k]], V[A[(k + 1) % 3]]; d = s1 - s0; L = d.length
            q = intersect_ray_tri(tv[0], tv[1], tv[2], d / L, s0, True)
            if q is not None and 1e-6 < (q - s0).length < L - 1e-6: hit = q; break
        if hit: real.append((a, b, tuple(round(x, 2) for x in hit))); break
print('ear self-crossing pairs %d' % len(real))
X = pickle.load(open(SD + 'ro_ovloc.pkl', 'rb')); R = X['R']; rg = X['rg']
for g in ('front', 'back', 'top', 'lower'):
    S = R[rg == g]; pk = S[np.argmax(S[:, 3])]; q = Vector(pk[:3]); fi = int(pk[6]); f = bm.faces[fi]
    near = [r for r in real if (Vector(r[2]) - q).length < 3]
    # sharpest dihedral within 3 mm and the faces of the hot strip
    hot = set(S[S[:, 3] > 0.1, 6].astype(int))
    dmax = []
    for h in hot:
        for e in bm.faces[h].edges:
            if len(e.link_faces) == 2: dmax.append(np.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal)))
    print('%-5s peak face %d area %.4f mm2 min-edge %.4f | self-crossings within 3 mm %d %s | hot faces %d: dihedral max %.1f p50 %.1f, count >150deg %d' % (
        g, fi, f.calc_area(), min(e.calc_length() for e in f.edges), len(near), [r[2] for r in near[:4]], len(hot), max(dmax) if dmax else -1, np.median(dmax) if dmax else -1, sum(1 for d in dmax if d > 150)))
pickle.dump(real, open(SD + 'ro_earchk.pkl', 'wb')); bm.free()
