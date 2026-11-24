import bpy, numpy as np
src=bpy.data.objects['_SC_Rest']
d=np.load('C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/4f83fb8d-4c15-40a8-bf3b-ae762dd7d0ea/scratchpad/hat/hat_new3.npz'); v=d['v']; f=d['f']
M=np.array(src.matrix_world.inverted()); vl=v@M[:3,:3].T+M[:3,3]
me=bpy.data.meshes.new('_SC_Rest_Rebuild')
me.from_pydata(vl.tolist(),[],f.tolist()); me.update()
for m in src.data.materials: me.materials.append(m)
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
o=bpy.data.objects.get('_SC_Rest_Rebuild')
if o is None:
    o=src.copy(); o.name='_SC_Rest_Rebuild'
    for c in src.users_collection: c.objects.link(o)
old=o.data; o.data=me
if old is not src.data and old.users==0: bpy.data.meshes.remove(old)
o['rebuild']='hat bottom = head top +0.2 clr, lower wall loft z<282 smoothed, rim plane = cuff bottom, cuff sweep + key slots recut; ears/brim not cut'
src.hide_set(True); o.hide_set(False); o.hide_render=False; src.hide_render=True
print(o.name,len(me.vertices),tuple(o.location))
