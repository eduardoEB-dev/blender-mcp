import bpy,bmesh,json,numpy as np
head=bpy.data.objects['PlushDog'];report=json.load(open(r'G:\Blender\blender-mcp\scratch\under_nose_fix_report.json'));results=[]
for name in ['PlushNose','_FIT_CUT_Nose']:
 part=bpy.data.objects[name];probe=bpy.data.objects.new('_under_nose_clearance_check',head.data.copy());bpy.context.scene.collection.objects.link(probe);probe.matrix_world=head.matrix_world.copy();probe.hide_render=True
 md=probe.modifiers.new('Check clearance only','BOOLEAN');md.solver='MANIFOLD';md.operation='INTERSECT';md.object=part
 me=bpy.data.meshes.new_from_object(probe.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);vol=abs(bm.calc_volume(signed=True))*abs(head.matrix_world.determinant());nf=len(bm.faces);bm.free();bpy.data.meshes.remove(me);old=probe.data;bpy.data.objects.remove(probe,do_unlink=True);bpy.data.meshes.remove(old)
 results.append({'object':name,'intersection_volume_mm3':vol,'faces':nf});print('CLEARANCE',json.dumps(results[-1]))
assert results[0]['intersection_volume_mm3']<.001,'Nose interference'
report['clearance_checks']=results;report['lower_groove']='Original centre-crease vertices and below-transition segments retained exactly; adjacent flanks blended';report['playback_stopped']=not any(w.screen.is_animation_playing for w in bpy.context.window_manager.windows)
# Validate final body and preserve existing component count.
bm=bmesh.new();bm.from_mesh(head.data);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free();assert not head.modifiers;assert '.sculpt_mask' not in head.data.attributes
assert bpy.context.mode=='OBJECT';report['nonmanifold_edges']=bad;report['vertices']=len(head.data.vertices)
head['under_nose_fix_report']=json.dumps(report);open(r'G:\Blender\blender-mcp\scratch\under_nose_fix_report.json','w').write(json.dumps(report,indent=2))
for ob in bpy.context.selected_objects:ob.select_set(False)
head.select_set(True);bpy.context.view_layer.objects.active=head
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'saved':True,'vertices':len(head.data.vertices),'nose_position':list(bpy.data.objects['PlushNose'].matrix_world.translation),'nonmanifold':bad,'playback_running':not report['playback_stopped']}))
