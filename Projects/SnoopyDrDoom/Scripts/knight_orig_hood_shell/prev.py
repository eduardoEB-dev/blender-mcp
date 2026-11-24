import bpy, bmesh, numpy as np, time
S=r'C:\Users\eduar\AppData\Local\Temp\hood'
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O=bpy.data.objects['Original_DogKnight']
for nm in ('_HoodCutter','TMP_HoodShell'):
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
d=np.load(S+'/cutter.npz'); v=d['V']; f=d['F']
me=bpy.data.meshes.new('_HoodCutter'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32))
me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32))
me.update(); me.validate()
cut=bpy.data.objects.new('_HoodCutter',me); bpy.context.scene.collection.objects.link(cut)
src=bmesh.from_edit_mesh(O.data) if O.mode=='EDIT' else None
nm=bpy.data.meshes.new('TMP_HoodShell')
if src: src.to_mesh(nm)
else: nm=O.data.copy()
ob=bpy.data.objects.new('TMP_HoodShell',nm); ob.matrix_world=O.matrix_world; bpy.context.scene.collection.objects.link(ob)
md=ob.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.object=cut; md.solver='MANIFOLD'
t=time.time(); dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg)
m2=bpy.data.meshes.new_from_object(ev); old=ob.data; ob.modifiers.clear(); ob.data=m2; assert ob.data==m2; bpy.data.meshes.remove(old)
cut.hide_set(True)
bm=bmesh.new(); bm.from_mesh(m2); bad=sum(1 for e in bm.edges if len(e.link_faces)!=2); vol=bm.calc_volume()*183.54**3; bm.free()
ob.location.x+=200
print('orig verts',len(O.data.vertices),'tmp',len(m2.vertices),'bad',bad,'vol cm3',round(vol/1000,2),round(time.time()-t,1),'s')
