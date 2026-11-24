import bpy, bmesh
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O=bpy.data.objects['Original_DogKnight']; assert O.mode=='OBJECT'
assert len(O.data.vertices)==136689, len(O.data.vertices)
H=bpy.data.objects['_HeadTest']; K=bpy.data.objects['_HoodTest']
assert len(H.data.vertices)==80600 and len(K.data.vertices)==196429, (len(H.data.vertices),len(K.data.vertices))
def keep_biggest(me):
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen=set(); isl=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); comp=[]
        while st:
            x=st.pop(); comp.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(comp)
    isl.sort(key=len,reverse=True)
    for c in isl[1:]: bmesh.ops.delete(bm,geom=c,context='VERTS')
    bad=sum(1 for e in bm.edges if len(e.link_faces)!=2)
    vol=bm.calc_volume(signed=True)*O.scale[0]**3
    bm.to_mesh(me); bm.free(); return len(isl),bad,round(vol)
ih=keep_biggest(H.data); ik=keep_biggest(K.data)
assert ih[1]==0 and ik[1]==0, (ih,ik)
# hood/body -> Original
new=K.data; old=O.data; O.data=new; assert O.data==new; new.name=old.name
bpy.data.meshes.remove(old); bpy.data.objects.remove(K)
# head -> Clean_Head in RefOriginal, moved up 70
col=O.users_collection[0]
hm=H.data; hm.name='Clean_Head'; head=bpy.data.objects.new('Clean_Head',hm); col.objects.link(head)
head.matrix_world=O.matrix_world; head.location=O.location+Vector((0,0,70))
bpy.data.objects.remove(H)
bpy.data.objects.remove(bpy.data.objects['_HeadCutter'])
for m in list(bpy.data.meshes):
    if m.users==0 and m.name.startswith('_'): bpy.data.meshes.remove(m)
bpy.ops.wm.save_mainfile()
O2=bpy.data.objects['Original_DogKnight']; H2=bpy.data.objects['Clean_Head']
print('saved',bpy.data.filepath,'Original',len(O2.data.vertices),'Clean_Head',len(H2.data.vertices),'islands removed',ih[0]-1,ik[0]-1,'vol head',ih[2],'hood',ik[2],'head loc',tuple(H2.location),'col',col.name,'dirty',bpy.data.is_dirty)
