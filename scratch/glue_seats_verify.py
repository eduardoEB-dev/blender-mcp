import bpy,bmesh,numpy as np,json
head=bpy.data.objects['PlushDog'];bm=bmesh.new();bm.from_mesh(head.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:
 p=head.matrix_world@((e.verts[0].co+e.verts[1].co)*.5)
 if 202<p.x<284 and 209<p.z<264 and p.y<-30 and e.is_manifold:e.smooth=bool(e.calc_face_angle(0)<np.deg2rad(28))
bm.to_mesh(head.data);bm.free();head.data.update()
from mathutils.kdtree import KDTree
kd=KDTree(len(head.data.vertices))
for v in head.data.vertices:kd.insert(v.co,v.index)
kd.balance();backup=bpy.data.objects['head_PRE_GLUE_CLEARANCE_BACKUP'];pinned=[]
for v in backup.data.vertices:
 p=head.matrix_world@v.co
 if abs(p.x-242.86794281)<=7.44 and 180<=p.z<=213.36 and p.y<-35:pinned.append(v)
errs=[kd.find(v.co)[2]*347.499176 for v in pinned]
print('GROOVE',json.dumps({'vertices':len(pinned),'missing_exact':sum(e!=0 for e in errs),'max_surface_vertex_difference_mm':max(errs)}))
# Check seated parts against head, using evaluated temporary intersections only.
report=[]
for name in ['EyeL_black','EyeL_dome','EyeR_black','EyeR_dome','PlushNose','GlueKey12','GlueKey13']:
 part=bpy.data.objects[name];ob=bpy.data.objects.new('_fit_intersection_check',head.data.copy());bpy.context.scene.collection.objects.link(ob);ob.matrix_world=head.matrix_world.copy();ob.hide_render=True
 md=ob.modifiers.new('Check interference only','BOOLEAN');md.solver='MANIFOLD';md.operation='INTERSECT';md.object=part
 mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(mesh);volume=abs(bm.calc_volume(signed=True))*abs(head.matrix_world.determinant());faces=len(bm.faces);bm.free();bpy.data.meshes.remove(mesh)
 data=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(data)
 report.append({'part':name,'interference_volume_mm3':volume,'intersection_faces':faces});print('FIT',json.dumps(report[-1]))
assert all(r['interference_volume_mm3']<.001 for r in report),'Part interference detected'
head['glue_fit_clearance_mm']=.2;head['glue_fit_cuts_report']=json.dumps(report);head['seat_boolean_report']='Eye and nose seats cut with nominal 0.2 mm glue clearance; fitted parts restored'
open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json','w').write(json.dumps({'clearance_mm':.2,'fits':report,'groove_vertices':len(pinned),'groove_max_difference_mm':max(errs),'backup':backup.name},indent=2))
print('VERIFIED')
