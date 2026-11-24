import bpy,bmesh,json
from pathlib import Path
c=bpy.data.objects['_SC_Rest_Rebuild']
t=c.copy();bpy.context.scene.collection.objects.link(t);mod=t.modifiers.new('Verify brim clearance preserved','BOOLEAN');mod.object=bpy.data.objects['_SC_Piece'];mod.operation='INTERSECT';mod.solver='EXACT';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);vol=abs(bm.calc_volume())*abs(c.matrix_world.determinant());bm.free();bpy.data.objects.remove(t,do_unlink=True);bpy.data.meshes.remove(me)

print(json.dumps({'baseline_brim_overlap_mm3':vol}))
