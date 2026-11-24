import bpy, numpy as np, bmesh, math
assert bpy.data.filepath.endswith('DoomSnoopy.blend')
h=bpy.data.objects['Clean_Head']; Mi=np.array(h.matrix_world.inverted())
def build(name,path):
    d=np.load(path); v,t=d['v'],d['t']; lv=v@Mi[:3,:3].T+Mi[:3,3]
    nm=bpy.data.meshes.new(name)
    nm.vertices.add(len(lv)); nm.vertices.foreach_set('co',lv.ravel().astype(np.float32))
    nm.loops.add(t.size); nm.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
    nm.polygons.add(len(t)); nm.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); nm.update(); nm.validate()
    bm=bmesh.new(); bm.from_mesh(nm)
    for f in bm.faces: f.smooth=True
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle()>math.radians(30): e.smooth=False
    bad=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume()*183.54**3; bm.to_mesh(nm); bm.free()
    return nm,bad,vol
o=bpy.data.objects['TMP_Head_Smooth']; assert o.mode=='OBJECT'
nm,bad,vol=build('TMP_Head_Smooth',r'C:/Users/eduar/AppData/Local/Temp/claude/bh/S9d_cut.npz')
old=o.data; o.data=nm; assert o.data==nm; bpy.data.meshes.remove(old)
print('TMP_Head_Smooth',len(nm.vertices),len(nm.polygons),'bad',bad,'vol',round(vol,1))
for n in ('Clean_Eye_L','Clean_Eye_R','Clean_Brow_L','Clean_Brow_R','Clean_Nose'):
    nn=n+'_Smooth'; assert bpy.data.objects.get(nn) is None, nn
    nm,bad,vol=build(nn,r'C:/Users/eduar/AppData/Local/Temp/claude/bh/spartd_'+n+'.npz')
    for m in bpy.data.objects[n].data.materials: nm.materials.append(m)
    ob=bpy.data.objects.new(nn,nm); ob.matrix_world=h.matrix_world.copy()
    for c in o.users_collection: c.objects.link(ob)
    print(nn,len(nm.vertices),'bad',bad,'vol',round(vol,2))
for n in ('PREV_Eye_L','PREV_Eye_R','PREV_Brow_L','PREV_Brow_R','PREV_Nose'):
    p=bpy.data.objects.get(n)
    if p: p.hide_set(True)
bpy.ops.wm.save_mainfile(); print('saved')
