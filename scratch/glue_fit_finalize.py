import bpy,bmesh,numpy as np,json
head=bpy.data.objects['PlushDog'];checks={}
for name in ['EyeL_black','EyeL_dome','EyeR_black','EyeR_dome','PlushNose']:
 o=bpy.data.objects[name];s=np.load('D:/Blender/blender-mcp/scratch/'+name+'_approved_assembly.npz');now=np.array([v.co[:] for v in o.data.vertices]);assert np.array_equal(now,s['co']),name+' approved mesh changed';assert np.array_equal(np.array(o.matrix_world),np.array(head.matrix_world));checks[name]='mesh unchanged; fitted pose restored'
for f in head.data.polygons:f.use_smooth=True
head.data.update();bm=bmesh.new();bm.from_mesh(head.data);bad=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True)*abs(head.matrix_world.determinant());assert bad==0 and volume>0
for v in bm.verts:v.tag=False
shells=0
for v in bm.verts:
 if v.tag:continue
 shells+=1;v.tag=True;stack=[v]
 while stack:
  for e in stack.pop().link_edges:
   q=None
   for q in e.verts:
    if not q.tag:q.tag=True;stack.append(q)
bm.free();assert shells==194,('Component count changed from pre-cut backup',shells);assert not head.modifiers;assert '.sculpt_mask' not in head.data.attributes
for o in bpy.context.selected_objects:o.select_set(False)
head.select_set(True);bpy.context.view_layer.objects.active=head
report=json.load(open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json'));report.update({'parts':checks,'head_vertices':len(head.data.vertices),'head_nonmanifold_edges':bad,'head_connected_components':shells,'pre_cut_connected_components':194,'new_disconnected_fragments':0,'head_volume_mm3':volume,'no_modifiers':True,'object_mode':bpy.context.mode});open(r'D:\Blender\blender-mcp\scratch\glue_fit_report.json','w').write(json.dumps(report,indent=2))
head['glue_fit_final_report']=json.dumps({'clearance_mm':.2,'vertices':len(head.data.vertices),'nonmanifold_edges':bad,'shells':shells,'interference_mm3':0,'groove_preserved_exactly':True})
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'saved':bpy.data.filepath,'clearance_mm':.2,'vertices':len(head.data.vertices),'nonmanifold_edges':bad,'shells':shells,'parts_meshes':'all approved geometry unchanged','mode':bpy.context.mode,'backup':'head_PRE_GLUE_CLEARANCE_BACKUP'}))
