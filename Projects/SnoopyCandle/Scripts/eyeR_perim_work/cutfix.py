# Repair self-intersections of _CUT_EyeR_Join (cutter copy only): delete crossing faces + ring, refill holes, iterate.
# Bridge-side clusters (near _FAIL markers) first. Original kept as hidden _CUT_EyeR_Join_ORIG. Eyes untouched. NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o = bpy.data.objects['_CUT_EyeR_Join']; M = o.matrix_world.copy()
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
assert o.data != bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].data
if '_CUT_EyeR_Join_ORIG' not in bpy.data.objects:
    bk = o.copy(); bk.data = o.data.copy(); bk.name = '_CUT_EyeR_Join_ORIG'
    for c in o.users_collection: c.objects.link(bk)
    bk.hide_set(True)
orig = bpy.data.objects['_CUT_EyeR_Join_ORIG']
mk = [x.location.copy() for x in bpy.data.objects if x.name.startswith('_FAIL_EyeRCut_')]
bm = bmesh.new(); bm.from_mesh(orig.data)  # always restart from untouched original
def pairs(bm):
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    vs = [M @ v.co for v in bm.verts]; fl = [tuple(v.index for v in f.verts) for f in bm.faces]
    T = BVHTree.FromPolygons(vs, fl); return [(i, j) for i, j in T.overlap(T) if i < j and not set(fl[i]) & set(fl[j])], vs, fl
log = []
for it in range(80):
    pr, vs, fl = pairs(bm)
    topo = set(f.index for e in bm.edges if (not e.is_manifold) or (len(e.link_faces) == 2 and not e.is_contiguous) for f in e.link_faces)
    topo |= set(f.index for v in bm.verts if any(e.is_boundary for e in v.link_edges) for f in v.link_faces)
    if not pr and not topo: break
    bad = set(x for p in pr for x in p) | topo
    cen = {f: M @ bm.faces[f].calc_center_median() for f in bad}
    # bridge-side first: only clusters within 3 mm of markers while any remain
    nearmk = [] if topo else [f for f in bad if min(((cen[f] - m).length for m in mk), default=99) < 3]
    sel = set(nearmk) if nearmk else bad
    ring = 1 + it // 8
    F = set(bm.faces[f] for f in sel)
    for r in range(ring):
        F |= set(g for f in list(F) for v in f.verts for g in v.link_faces)
    bmesh.ops.delete(bm, geom=list(F), context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # pinch verts (bow-ties): remove their faces too
    for k in range(5):
        pin = [v for v in bm.verts if sum(1 for e in v.link_edges if e.is_boundary) > 2]
        if not pin: break
        bmesh.ops.delete(bm, geom=list(set(f for v in pin for f in v.link_faces)), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # fill each boundary loop separately, projected along its mean neighbour normal
    be = set(e for e in bm.edges if e.is_boundary); loops = []
    while be:
        e0 = be.pop(); lp = [e0]; v = e0.verts[1]; start = e0.verts[0]; guard = 0
        while v != start and guard < 5000:
            guard += 1
            nx = [e for e in v.link_edges if e in be]
            if not nx: break
            e = nx[0]; be.discard(e); lp.append(e); v = e.other_vert(v)
        loops.append(lp)
    newf = []
    for lp in loops:
        n = Vector()
        for e in lp:
            for f in e.link_faces: n += f.normal
        n.normalize()
        r = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=lp, normal=n)
        fs = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]
        if not fs or any(not e.is_manifold for e in lp):
            bmesh.ops.delete(bm, geom=fs, context='FACES_ONLY') if fs else None
            r = bmesh.ops.holes_fill(bm, edges=[e for e in lp if e.is_valid], sides=0); fs = r['faces']
            fs = bmesh.ops.triangulate(bm, faces=fs, quad_method='BEAUTY', ngon_method='BEAUTY')['faces']
        newf += fs
    # orient new faces consistently with old neighbours (flood over new islands)
    nset = set(newf); seen = set()
    for f0 in newf:
        if f0 in seen or not f0.is_valid: continue
        isl = [f0]; seen.add(f0); q = [f0]
        while q:
            f = q.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g in nset and g not in seen: seen.add(g); isl.append(g); q.append(g)
        # make island internally consistent first
        bmesh.ops.recalc_face_normals(bm, faces=isl)
        votes = 0
        for f in isl:
            for lo in f.loops:
                e = lo.edge
                for g in e.link_faces:
                    if g is f or g in nset: continue
                    # same direction on shared edge = inconsistent
                    gl = [l for l in g.loops if l.edge == e][0]
                    votes += -1 if gl.vert == lo.vert else 1
        if votes < 0:
            bmesh.ops.reverse_faces(bm, faces=isl)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    log.append((it, len(pr), len(sel), 'bridge' if nearmk else 'all', ring, len(F), nm, wn))
    print('iter %d: pairs %d, seeds %d (%s), ring %d, removed faces %d, nonmanifold after fill %d, winding errs %d' % log[-1])
pr, vs, fl = pairs(bm)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
vol = bm.calc_volume(signed=True) * M.to_scale()[0] ** 3
print('REPAIRED cutter: self-int pairs %d, nonmanifold %d, open %d, faces %d, signed volume %.2f (orig %.2f)' % (len(pr), nm, op, len(bm.faces), vol, sum(0 for _ in [0]) + (lambda b: (b.from_mesh(orig.data), b.calc_volume(signed=True))[1])(bmesh.new()) * M.to_scale()[0] ** 3))
bm.to_mesh(o.data); bm.free(); o.data.update()
# deviation from original (both ways), world mm
def bvh(ob):
    Mw = ob.matrix_world; v = [Mw @ x.co for x in ob.data.vertices]; return BVHTree.FromPolygons(v, [tuple(p.vertices) for p in ob.data.polygons]), v
TO, VO = bvh(orig); TN, VN = bvh(o)
d1 = [TO.find_nearest(v)[3] for v in VN]; d2 = [TN.find_nearest(v)[3] for v in VO]
print('DEVIATION new->orig max %.4f p99 %.4f | orig->new max %.4f p99 %.4f mm' % (max(d1), np.percentile(d1, 99), max(d2), np.percentile(d2, 99)))
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
print('BACK depth (min h along eye axis): orig %.4f new %.4f' % (min((v - C0).dot(AX) for v in VO), min((v - C0).dot(AX) for v in VN)))
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('cutter world matrix == EyeR join:', [list(r) for r in o.matrix_world] == [list(r) for r in bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].matrix_world])
