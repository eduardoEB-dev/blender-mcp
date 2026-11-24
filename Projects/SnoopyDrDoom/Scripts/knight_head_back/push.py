import bpy, numpy as np
from mathutils import Matrix
assert bpy.data.filepath.endswith('DoomSnoopy.blend'), bpy.data.filepath
h=bpy.data.objects['Clean_Head']
assert h.mode=='OBJECT' and len(h.data.vertices)==74903, (h.mode,len(h.data.vertices))
d=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/bh/final6.npz'); v,t=d['v'],d['t']
Mi=np.array(h.matrix_world.inverted())
lv=v@Mi[:3,:3].T+Mi[:3,3]
old=bpy.data.objects.get('TMP_Head_Full')
if old: bpy.data.objects.remove(old)
me=bpy.data.meshes.new('TMP_Head_Full')
me.vertices.add(len(lv)); me.vertices.foreach_set('co',lv.ravel().astype(np.float32))
me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32))
me.update(); me.validate()
o=bpy.data.objects.new('TMP_Head_Full',me); o.matrix_world=h.matrix_world.copy()
for c in h.users_collection: c.objects.link(o)
if h.data.materials: o.data.materials.append(h.data.materials[0])
h.hide_set(True)
import bmesh
bm=bmesh.new(); bm.from_mesh(me); bad=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume()*183.54**3; bm.free()
bpy.ops.wm.save_mainfile()
print('TMP_Head_Full verts',len(me.vertices),'faces',len(me.polygons),'bad edges',bad,'vol mm3',round(vol,1),'Clean_Head hidden, saved',bpy.data.filepath)
