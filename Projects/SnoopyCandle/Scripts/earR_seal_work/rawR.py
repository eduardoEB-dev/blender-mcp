import bpy, bmesh
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; K = bpy.data.objects['_TMP_CUT_EarR_v1']; coll = D.users_collection[0]
t = bpy.data.objects.new('_TMP_TRY', D.data.copy()); coll.objects.link(t); t.matrix_world = D.matrix_world; t.hide_set(True)
m = t.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = K; m.use_self = False
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
Tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); tm = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(tm)
bm = bmesh.new(); bm.from_mesh(Tm)
bad = [e for e in bm.edges if not e.is_manifold]
near = [e for e in bad if 500 < e.verts[0].co.x < 545 and -45 < e.verts[0].co.y < 40]
print('RAW boolean: nonmanifold %d (near right ear %d)' % (len(bad), len(near)))
for e in near[:10]: print('  ', tuple(round(x, 3) for x in (e.verts[0].co + e.verts[1].co) / 2), len(e.link_faces), '%.4f' % e.calc_length())
# sealed itself there?
b2 = bmesh.new(); b2.from_mesh(D.data)
print('SEALED nonmanifold', sum(1 for e in b2.edges if not e.is_manifold))
# faces of sealed near the 4-face spot
from mathutils import Vector
c = Vector((513.7, 18.14, 259.35)); fs = [f for f in b2.faces if (f.calc_center_median() - c).length < 1.0]
print('sealed faces within 1 mm of spot: %d; zero-ish area %d; verts on plane %d' % (len(fs), sum(1 for f in fs if f.calc_area() < 1e-4), sum(1 for f in fs for v in f.verts if abs(v.co.z - 259.62) < 1e-4)))
for f in fs[:8]: print('   area %.2e normal %s verts %s' % (f.calc_area(), tuple(round(x, 2) for x in f.normal), [tuple(round(x, 3) for x in v.co) for v in f.verts]))
b2.free(); bm.free(); bpy.data.meshes.remove(Tm)
