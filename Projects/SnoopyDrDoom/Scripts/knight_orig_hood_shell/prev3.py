import bpy, bmesh, numpy as np
S=r'C:\Users\eduar\AppData\Local\Temp\hood'
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend')
O=bpy.data.objects['Original_DogKnight']; assert O.mode=='OBJECT'
def mk(nm,path):
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
    d=np.load(path); v=d['V']; f=d['F']
    me=bpy.data.meshes.new(nm); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32))
    me.update(); me.validate(); ob=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(ob); return ob
cut=mk('_HoodCutter',S+'/cutter.npz'); add=mk('_HoodAdder',S+'/adder2.npz')
nm='TMP_HoodShell_Fixed'
if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
ob=bpy.data.objects.new(nm,O.data.copy()); ob.matrix_world=O.matrix_world; bpy.context.scene.collection.objects.link(ob)
for op,tgt in (('DIFFERENCE',cut),('UNION',add)):
    md=ob.modifiers.new('b','BOOLEAN'); md.operation=op; md.object=tgt; md.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old=ob.data; ob.modifiers.clear(); ob.data=m2; assert ob.data==m2; bpy.data.meshes.remove(old)
cut.hide_set(True); add.hide_set(True)
bm=bmesh.new(); bm.from_mesh(ob.data)
seen=set(); comps=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); c=[]
    while st:
        x=st.pop(); c.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    comps.append(c)
comps.sort(key=len)
for c in comps[:-1]: bmesh.ops.delete(bm,geom=c,context='VERTS')
bm.to_mesh(ob.data); bad=sum(1 for e in bm.edges if len(e.link_faces)!=2); vol=bm.calc_volume()*183.54**3/1000; bm.free()
ob.location.x+=200
bpy.data.objects['TMP_HoodShell'].hide_set(True)
print('islands dropped',[len(c) for c in comps[:-1]],'verts',len(ob.data.vertices),'bad',bad,'vol',round(vol,2))
