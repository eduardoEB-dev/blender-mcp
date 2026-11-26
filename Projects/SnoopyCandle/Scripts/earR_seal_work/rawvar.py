# In memory trials only: raw Exact Difference variants on copies of the sealed head; report nonmanifold/open edges near the right ear.
import bpy, bmesh, time
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; K = bpy.data.objects['_TMP_CUT_EarR_v1']; coll = D.users_collection[0]
def run(tri_local, use_self):
    t0 = time.time(); me = D.data.copy()
    if tri_local:
        bm = bmesh.new(); bm.from_mesh(me)
        fs = [f for f in bm.faces if len(f.verts) > 3 and 500 < f.calc_center_median().x < 545 and -48 < f.calc_center_median().y < 42 and 175 < f.calc_center_median().z < 268]
        bmesh.ops.triangulate(bm, faces=fs, quad_method='BEAUTY', ngon_method='EAR_CLIP'); bm.to_mesh(me); bm.free(); nt = len(fs)
    else: nt = 0
    t = bpy.data.objects.new('_TMP_TRY', me); coll.objects.link(t); t.hide_set(True)
    m = t.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = K; m.use_self = use_self
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    Tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(Tm)
    bad = [e for e in bm.edges if not e.is_manifold]
    near = [e for e in bad if 500 < e.verts[0].co.x < 545 and -48 < e.verts[0].co.y < 42 and 175 < e.verts[0].co.z < 268]
    print('tri_local=%s (%d ngons) use_self=%s: nonmanifold total %d, near right ear %d %s | %.0fs' % (tri_local, nt, use_self, len(bad), len(near), [tuple(round(x, 2) for x in e.verts[0].co) for e in near[:4]], time.time() - t0))
    bm.free(); return Tm
for tl, us in ((True, False), (False, True), (True, True)):
    Tm = run(tl, us); bpy.data.meshes.remove(Tm)
