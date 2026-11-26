import bpy,bmesh,json
from pathlib import Path
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
report=[]
for target_name in ['_SC_Piece','_SC_Rest_Rebuild']:
 target=bpy.data.objects[target_name]
 for ear_name in ['PlushEarL','PlushEarR']:
  ear=bpy.data.objects[ear_name];temp=target.copy();temp.name='ear_fit_check_TEMP';bpy.context.scene.collection.objects.link(temp)
  me=None
  try:
   mod=temp.modifiers.new('Read-only ear interference check','BOOLEAN');mod.object=ear;mod.operation='INTERSECT';mod.solver='MANIFOLD';bpy.context.view_layer.update()
   me=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);volume=abs(bm.calc_volume())*abs(target.matrix_world.determinant());bm.free()
   report.append({'target':target_name,'ear':ear_name,'overlap_mm3':volume,'intersection_faces':len(me.polygons)})
  finally:
   bpy.data.objects.remove(temp,do_unlink=True)
   if me is not None and me.users==0:bpy.data.meshes.remove(me)
Path(r'G:/Blender/blender-mcp/scratch/ear_hat_brim_interference.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
