import bpy,bmesh,json
head=bpy.data.objects['PlushDog'];nose=bpy.data.objects['PlushNose'];base=bpy.data.meshes[head['seat_filled_surface_mesh']]
assert len(head.data.vertices)==len(base.vertices)
assert all(a.co==b.co for a,b in zip(head.data.vertices,base.vertices)),'Head differs from filled inspection state'
checks={}
for o in [head,nose]:
 bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free()
 assert not o.modifiers
 assert '.sculpt_mask' not in o.data.attributes
 checks[o.name]={'vertices':len(o.data.vertices),'nonmanifold_edges':bad,'mode':o.mode,'modifiers':0}
head['seat_boolean_report']=json.dumps({'eye_cuts':'undone','nose_cut':'undone','status':'smooth filled head; user must inspect parts before insertion and cutting'})
for o in bpy.context.selected_objects:o.select_set(False)
nose.hide_set(False);nose.select_set(True);bpy.context.view_layer.objects.active=nose
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'checks':checks,'head_cuts':'none','eyes':'unchanged and kept separate','nose':'selected for inspection','backup':'nose_PRE_SMOOTH_BACKUP','saved':bpy.data.filepath}))
