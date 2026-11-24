import bpy,bmesh
for name in ['PlushHat','_PJ_original','_PJ_visible_brim','_PJ_internal_core','_PJ_internal_slide_channel','_PJ_fitting_pocket','_PJ_repaired_hat']:
 o=bpy.data.objects.get(name)
 if not o:continue
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
 print(name,'signed volume',bm.calc_volume(signed=True),'unsigned',bm.calc_volume(),'bad',sum(not e.is_manifold for e in bm.edges))
 bm.free()
