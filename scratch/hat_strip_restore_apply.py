import bpy,numpy as np,json
h=bpy.data.objects['_SC_Rest_Rebuild'];s=np.load(r'G:/Blender/blender-mcp/scratch/hat_strip_restore_source.npz');v=np.load(r'G:/Blender/blender-mcp/scratch/hat_strip_restore_target.npy')
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
assert len(v)==len(h.data.vertices)
a=np.empty(v.size);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(h.matrix_world)
assert np.max(np.abs(a@m[:3,:3].T+m[:3,3]-s['v']))<1e-4,'Hat changed since preparation'
b=h.copy();b.data=h.data.copy();b.name='hat_BEFORE_SOURCE_EDGE_RESTORE';bpy.context.collection.objects.link(b);b.hide_set(True);b.hide_render=True
mi=np.linalg.inv(m);local=v@mi[:3,:3].T+mi[:3,3];h.data.vertices.foreach_set('co',local.ravel());h.data.update()
print(json.dumps({'applied':True,'backup':b.name,'boolean_applied':False,'saved':False}))

for ob in bpy.context.selected_objects:ob.select_set(False)
h.select_set(True);bpy.context.view_layer.objects.active=h
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_location=(253.3893,23.8617,299.)
  area.spaces.active.region_3d.view_rotation=(.2520721257,.2038619816,.594869256,.7355477214)
  area.spaces.active.region_3d.view_distance=111.03247
