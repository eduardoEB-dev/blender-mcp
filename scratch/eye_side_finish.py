import bpy,bmesh,numpy as np,json
checks=[]
for name in ['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome']:
 o=bpy.data.objects[name];b=bpy.data.objects[name+'_SIDE_BACKUP'];bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free();assert not o.modifiers
 changed=sum(v.co!=old.co for v,old in zip(o.data.vertices,b.data.vertices));
 if 'dome' in name:assert changed==0
 checks.append({'object':name,'vertices':len(o.data.vertices),'changed':changed,'nonmanifold_edges':bad})
left=bpy.data.objects['EyeL_black'];right=bpy.data.objects['EyeR_black'];p=np.array([(left.matrix_world@v.co)[:] for v in left.data.vertices]);q=np.array([(right.matrix_world@v.co)[:] for v in right.data.vertices]);p[:,0]=2*242.8679428100586-p[:,0];mirror_error=float(np.linalg.norm(p-q,axis=1).max());assert mirror_error<.0002
head=bpy.data.objects['PlushDog'];base=bpy.data.meshes[head['seat_filled_surface_mesh']];assert all(v.co==w.co for v,w in zip(head.data.vertices,base.vertices))
for o in bpy.context.selected_objects:o.select_set(False)
left.select_set(True);right.select_set(True);bpy.context.view_layer.objects.active=left
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'checks':checks,'max_mirror_error_mm':mirror_error,'head':'unchanged filled surface, no cuts','mode':bpy.context.mode,'saved':True}))
