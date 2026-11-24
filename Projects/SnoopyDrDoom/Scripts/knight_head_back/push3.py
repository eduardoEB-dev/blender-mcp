import bpy, numpy as np, bmesh, math
assert bpy.data.filepath.endswith('DoomSnoopy.blend')
h=bpy.data.objects['Clean_Head']; assert len(h.data.vertices)==74903
d=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/bh/S8d_cut.npz'); v,t=d['v'],d['t']
Mi=np.array(h.matrix_world.inverted()); lv=v@Mi[:3,:3].T+Mi[:3,3]
old=bpy.data.objects.get('TMP_Head_Smooth')
assert old is None
nm=bpy.data.meshes.new('TMP_Head_Smooth')
nm.vertices.add(len(lv)); nm.vertices.foreach_set('co',lv.ravel().astype(np.float32))
nm.loops.add(t.size); nm.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
nm.polygons.add(len(t)); nm.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); nm.update(); nm.validate()
for m in h.data.materials: nm.materials.append(m)
# smooth shading, sharp edges > 30 deg
bm=bmesh.new(); bm.from_mesh(nm)
for f in bm.faces: f.smooth=True
ns=0
for e in bm.edges:
    if len(e.link_faces)==2 and e.calc_face_angle()>math.radians(30): e.smooth=False; ns+=1
bad=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume()*183.54**3
bm.to_mesh(nm); bm.free()
o=bpy.data.objects.new('TMP_Head_Smooth',nm); o.matrix_world=h.matrix_world.copy()
for c in h.users_collection: c.objects.link(o)
tf=bpy.data.objects.get('TMP_Head_Full')
if tf: tf.hide_set(True)
bpy.ops.wm.save_mainfile()
print('TMP_Head_Smooth verts',len(nm.vertices),'tris',len(nm.polygons),'sharp edges',ns,'bad',bad,'vol',round(vol,1),'saved')
