import bpy,numpy as np,json
h=bpy.data.objects['_SC_Rest_Rebuild'];s=np.load(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz');v=np.load(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_target.npy')
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
assert len(v)==len(h.data.vertices)
a=np.empty(v.size);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(h.matrix_world)
assert np.max(np.abs(a@m[:3,:3].T+m[:3,3]-s['v']))<1e-4,'Hat changed since preparation'
b=h.copy();b.data=h.data.copy();b.name='hat_BEFORE_CORNER_MIRROR';bpy.context.collection.objects.link(b);b.hide_set(True);b.hide_render=True
mi=np.linalg.inv(m);local=v@mi[:3,:3].T+mi[:3,3];h.data.vertices.foreach_set('co',local.ravel());h.data.update()
print(json.dumps({'applied':True,'backup':b.name,'boolean_applied':False,'saved':False}))
