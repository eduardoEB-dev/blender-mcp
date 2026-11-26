# Live Blender: resolve self-intersections of the CUTTER copy only (Exact self-union, use_self) -> _TMP_CUT_EarL_Clean. Ear untouched. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
K = bpy.data.objects['_TMP_CUT_EarL']; coll = K.users_collection[0]
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized()
def real(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table()
    T = BVHTree.FromBMesh(bm); n = 0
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
        n += hit
    bm.free(); return n
def stats(me):
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); nc = 0
    for v in bm.verts:
        if v.index in seen: continue
        nc += 1; st = [v]; seen.add(v.index)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
    lv = {}
    for f in bm.faces:
        if f.normal.dot(N0) > 0.995: h = round(f.calc_center_median().dot(N0), 3); lv[h] = lv.get(h, 0) + f.calc_area()
    r = 'verts %d shells %d nonmanifold %d open %d winding %d vol %.1f seat %s' % (len(me.vertices), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), {k: round(v, 1) for k, v in lv.items() if v > 1})
    bm.free(); return r
dum = bpy.data.objects.get('_TMP_CUT_dummy')
if dum is None:
    dm = bpy.data.meshes.new('_TMP_CUT_dummy'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.transform(__import__('mathutils').Matrix.Translation((900, 900, 900))); bm.to_mesh(dm); bm.free()
    dum = bpy.data.objects.new('_TMP_CUT_dummy', dm); coll.objects.link(dum); dum.hide_set(True)
t = bpy.data.objects.new('_TMP_CUT_tmp', K.data.copy()); coll.objects.link(t); t.matrix_world = K.matrix_world
m = t.modifiers.new('self', 'BOOLEAN'); m.operation = 'UNION'; m.solver = globals().get('SOLVER', 'EXACT'); m.use_self = True; m.object = dum
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); tm = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(tm)
# drop the dummy cube shell
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > 800], context='VERTS'); bm.to_mesh(me); bm.free()
dmd = dum.data; bpy.data.objects.remove(dum); bpy.data.meshes.remove(dmd)
print('CUTTER before:', stats(K.data), '| real crossings', real(K.data))
print('CUTTER clean :', stats(me), '| real crossings', real(me))
o = bpy.data.objects.get('_TMP_CUT_EarL_Clean')
if o: old = o.data; o.data = me; bpy.data.meshes.remove(old)
else: o = bpy.data.objects.new('_TMP_CUT_EarL_Clean', me); coll.objects.link(o)
me.name = '_TMP_CUT_EarL_Clean'; o.matrix_world = K.matrix_world; o.display_type = 'WIRE'; o.hide_set(True)
