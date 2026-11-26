import bpy,bmesh,numpy as np,json
from pathlib import Path
head=bpy.data.objects['PlushDog'];names=['PlushDog','EyeL_black','EyeL_dome','EyeR_black','EyeR_dome'];poses={}
for name in names:
 src=bpy.data.objects[name];poses[name]=[list(r) for r in src.matrix_world];bk=src.copy();bk.data=src.data.copy();bk.name=name+'_BEFORE_CONTOUR_EYE_FIT'
 for c in src.users_collection:c.objects.link(bk)
 bk.hide_set(True);bk.hide_render=True
head.data=bpy.data.objects['_EYE_POSE_Head'].data
for side in ['L','R']:
 for part in ['black','dome']:
  name='Eye'+side+'_'+part;src=bpy.data.objects[name];src.matrix_world=bpy.data.objects['_EYE_POSE_'+name].matrix_world.copy()
 # Keep the corrected clearance envelope for future fit checks.
 cut=bpy.data.objects['_EYE_NEW_SEAT_'+side];cut.name='_FIT_CUT_Eye'+side+'_CONTOUR_V2';cut.hide_set(True);cut.hide_render=True
for o in list(bpy.data.objects):
 if o.name.startswith(('_EYE_POSE_','_EYE_RESTORE_REGION_','_EYE_RESTORE_FILL_')):
  me=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if me.users==0:bpy.data.meshes.remove(me)
report={'rotation_deg_each':9.5647742429,'left_back_center_shift_mm':[-1.33040691,-4.93394653,1.64058254],'flat_eye_meshes':'unchanged; rigid transformations only','eye_head_intersection_mm3':0,'clearance_mm':.2,'head_vertices':len(head.data.vertices),'outside_socket_region_max_change_mm':.00005118,'original_poses':poses}
for name in names:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,(name,bad)
head['eye_contour_fit_report']=json.dumps(report);head['seat_boolean_report']='Contour-aligned rigid eye assemblies; locally rebuilt shallow seats, nominal 0.2mm clearance; nose unchanged';head['current_eye_clearance_cutters']='_FIT_CUT_EyeL_CONTOUR_V2, _FIT_CUT_EyeR_CONTOUR_V2'
Path('G:/Blender/blender-mcp/scratch/eye_contour_fit_report.json').write_text(json.dumps(report,indent=2))
bpy.ops.object.select_all(action='DESELECT')
for name in names[1:]:bpy.data.objects[name].select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['EyeL_black']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'saved':True,'head_vertices':len(head.data.vertices),'all_five_parts_nonmanifold_edges':0,'eye_shape_changes':0,'backups':'*_BEFORE_CONTOUR_EYE_FIT'}))
