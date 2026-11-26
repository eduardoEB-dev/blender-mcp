# Live Blender: local degenerate/sliver cleanup on recut dup (faces within 1 mm of seated ear). Collapse edges < LMIN, dissolve zero-area.
# Reports duplicate verts and real (crossing) self-intersections before/after. Keeps pre-clean copy in memory. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
LMIN = float(globals().get('LMIN', 0.005)); APPLY = globals().get('APPLY', True)
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; E = bpy.data.objects['V5_PlushEarL']
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
c0 = Vector((404, -22, 225))
def near(p, r=1.0): return (p - c0).length < 55 and TE.find_nearest(p, r)[0] is not None
def minang(f):
    vs = [v.co for v in f.verts]; out = []
    for k in range(len(vs)):
        a = vs[(k + 1) % len(vs)] - vs[k]; b = vs[k - 1] - vs[k]
        out.append(0 if a.length < 1e-12 or b.length < 1e-12 else math.degrees(a.angle(b)))
    return min(out)
def tri_cross(bm):
    # real intersections: BVH overlap pairs (no shared verts) where a segment of one tri pierces the interior of the other
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    T = BVHTree.FromBMesh(bm); pairs = [(i, j) for i, j in T.overlap(T) if i < j]
    from mathutils.geometry import intersect_ray_tri
    real = []
    for i, j in pairs:
        fi, fj = bm.faces[i], bm.faces[j]
        if (fi.calc_center_median() - c0).length > 60: continue
        if set(fi.verts) & set(fj.verts): continue
        hit = False
        for fa, fb in ((fi, fj), (fj, fi)):
            tb = [v.co for v in fb.verts]
            if len(tb) != 3: continue
            va = [v.co for v in fa.verts]
            for k in range(len(va)):
                a, b = va[k], va[(k + 1) % len(va)]; d = b - a; L = d.length
                if L < 1e-9: continue
                p = intersect_ray_tri(tb[0], tb[1], tb[2], d / L, a, True)
                if p is not None and 1e-6 < (p - a).length < L - 1e-6:
                    # exclude touching at the tri's own edges/verts
                    if min((p - q).length for q in tb) > 1e-5: hit = True; break
            if hit: break
        if hit: real.append((i, j))
    return pairs, real
bm = bmesh.new(); bm.from_mesh(D.data)
kd = KDTree(len(bm.verts))
for v in bm.verts: kd.insert(v.co, v.index)
kd.balance()
dup = sum(1 for v in bm.verts if near(v.co, 2.0) and len(kd.find_range(v.co, 1e-6)) > 1)
pairs, real = tri_cross(bm)
loc = [f for f in bm.faces if near(f.calc_center_median())]
print('BEFORE: dup-position verts near cut %d; overlap pairs %d, REAL crossings <60mm %d; faces near cut %d deg(area<1e-6) %d minang<0.1 %d' % (dup, len(pairs), len(real), len(loc), sum(1 for f in loc if f.calc_area() < 1e-6), sum(1 for f in loc if minang(f) < 0.1)))
for i, j in real[:6]: print('   real', tuple(round(x, 2) for x in bm.faces[i].calc_center_median()), tuple(round(x, 2) for x in bm.faces[j].calc_center_median()))
if APPLY:
    bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_predeg') or D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_predeg'
    for it in range(6):
        es = [e for e in bm.edges if e.calc_length() < LMIN and near((e.verts[0].co + e.verts[1].co) / 2, 1.5)]
        if not es: break
        bmesh.ops.collapse(bm, edges=es, uvs=False)
    bmesh.ops.dissolve_degenerate(bm, dist=LMIN, edges=[e for e in bm.edges if near((e.verts[0].co + e.verts[1].co) / 2, 1.5)])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and near(f.calc_center_median(), 1.5)])
    pairs, real = tri_cross(bm)
    loc = [f for f in bm.faces if near(f.calc_center_median())]
    print('AFTER : overlap pairs %d, REAL crossings <60mm %d; faces near cut %d deg %d minang<0.1 %d minang<1 %d' % (len(pairs), len(real), len(loc), sum(1 for f in loc if f.calc_area() < 1e-6), sum(1 for f in loc if minang(f) < 0.1), sum(1 for f in loc if minang(f) < 1)))
    for i, j in real[:6]: print('   real', tuple(round(x, 2) for x in bm.faces[i].calc_center_median()), tuple(round(x, 2) for x in bm.faces[j].calc_center_median()))
    print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
    bm.to_mesh(D.data); D.data.update()
bm.free()
# same real-crossing metric on the original head for reference
bo = bmesh.new(); bo.from_mesh(bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief'].data); po, ro = tri_cross(bo); bo.free()
print('ORIGINAL head: overlap pairs %d, REAL crossings <60mm %d' % (len(po), len(ro)))
