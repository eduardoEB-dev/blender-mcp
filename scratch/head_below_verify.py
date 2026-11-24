import bpy,bmesh,json
x=bpy.data.objects['PlushDog'];b=bpy.data.objects['head_BELOW_NOSE_BACKUP'];bm=bmesh.new();bm.from_mesh(x.data)
changed=[i for i,(v,w) in enumerate(zip(x.data.vertices,b.data.vertices)) if v.co!=w.co]
print(json.dumps({'changed':len(changed),'nonmanifold':sum(not e.is_manifold for e in bm.edges),'backup_hidden':b.hide_get(),'original_backup_retained':bpy.data.objects.get('head_BACKUP') is not None,'mode':x.mode,'mask_removed':'.sculpt_mask' not in x.data.attributes,'modifiers':len(x.modifiers),'all_changed_below_nose':all((x.matrix_world@x.data.vertices[i].co).z<223.24 for i in changed)}));bm.free()
