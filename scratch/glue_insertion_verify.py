import bpy,bmesh,numpy as np,json
from mathutils import Vector
head=bpy.data.objects['PlushDog'];results=[]
# Sample the actual straight insertion paths, moving only temporary test copies.
for name,n in [('EyeL_black',(.25256,.91693,-.30897)),('EyeL_dome',(.25256,.91693,-.30897)),('EyeR_black',(-.25256,.91693,-.30897)),('EyeR_dome',(-.25256,.91693,-.30897)),('PlushNose',(.01191,.91359,-.40647))]:
 src=bpy.data.objects[name];axis=Vector(n).normalized();probe=bpy.data.objects.new('_insertion_path_probe',src.data);bpy.context.scene.collection.objects.link(probe);probe.hide_render=True
 try:
  for d in [1,3,6]:
   probe.matrix_world=src.matrix_world.copy();probe.matrix_world.translation-=d*axis
   check=bpy.data.objects.new('_insertion_head_check',head.data);bpy.context.scene.collection.objects.link(check);check.matrix_world=head.matrix_world.copy();check.hide_render=True
   md=check.modifiers.new('Insertion path check','BOOLEAN');md.solver='MANIFOLD';md.operation='INTERSECT';md.object=probe
   mesh=bpy.data.meshes.new_from_object(check.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(mesh);vol=abs(bm.calc_volume(signed=True))*abs(head.matrix_world.determinant());bm.free();bpy.data.meshes.remove(mesh);bpy.data.objects.remove(check,do_unlink=True)
   results.append({'part':name,'outward_offset_mm':d,'interference_mm3':vol});assert vol<.001,(name,d,vol)
 finally:bpy.data.objects.remove(probe,do_unlink=True)
print(json.dumps({'insertion_poses_checked':len(results),'maximum_interference_mm3':max(r['interference_mm3'] for r in results)}))
report=json.load(open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json'));report['insertion_path_checks']=results;open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json','w').write(json.dumps(report,indent=2))
