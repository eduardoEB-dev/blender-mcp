import bpy, bmesh, numpy as np, time
S=r'C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\81e12597-abce-4770-8214-1654489c1184\scratchpad\head'
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O=bpy.data.objects['Original_DogKnight']; assert O.mode=='OBJECT', O.mode
assert len(O.data.vertices)==136689, len(O.data.vertices)
for nm in ('_HeadCutter','_HeadTest','_HoodTest'):
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
d=np.load(S+'/'+CUT); v=d['v']; f=d['f']
me=bpy.data.meshes.new('_HeadCutter'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32))
me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32))
me.update(); me.validate()
cut=bpy.data.objects.new('_HeadCutter',me); bpy.context.scene.collection.objects.link(cut); cut.hide_set(True)
def stats(m):
    bm=bmesh.new(); bm.from_mesh(m)
    bad=sum(1 for e in bm.edges if len(e.link_faces)!=2)
    seen=set(); isl=[]
    for vv in bm.verts:
        if vv.index in seen: continue
        st=[vv]; seen.add(vv.index); n=0
        while st:
            x=st.pop(); n+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(n)
    vol=bm.calc_volume(signed=True)*183.5399627685547**3; bm.free()
    return len(m.vertices),bad,sorted(isl,reverse=True)[:6],round(vol)
res={}
for nm,op in (('_HeadTest','INTERSECT'),('_HoodTest','DIFFERENCE')):
    t=time.time()
    ob=bpy.data.objects.new(nm,O.data.copy()); ob.matrix_world=O.matrix_world; bpy.context.scene.collection.objects.link(ob)
    md=ob.modifiers.new('b','BOOLEAN'); md.operation=op; md.object=cut; md.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg)
    nm2=bpy.data.meshes.new_from_object(ev); old=ob.data; ob.modifiers.clear(); ob.data=nm2; assert ob.data==nm2; bpy.data.meshes.remove(old)
    res[nm]=(stats(nm2),round(time.time()-t,1))
print('orig',stats(O.data)); print(res)
