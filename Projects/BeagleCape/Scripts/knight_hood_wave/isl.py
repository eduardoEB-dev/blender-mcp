import bpy,bmesh
o=bpy.data.objects['TMP_W2'];bm=bmesh.new();bm.from_mesh(o.data)
seen=set();kill=[]
for f in bm.faces:
    if f in seen:continue
    st=[f];isl=[]
    while st:
        x=st.pop()
        if x in seen:continue
        seen.add(x);isl.append(x)
        for v in x.verts: st+=[g for g in v.link_faces if g not in seen]
    if len(isl)<200:
        c=sum((v.co for g in isl for v in g.verts),__import__('mathutils').Vector())/sum(len(g.verts) for g in isl)
        if 360<c.x<435 and -15<c.y<40 and 85<c.z<105: kill+=isl
vs={v for f in kill for v in f.verts}
bmesh.ops.delete(bm,geom=list(vs),context='VERTS')
bm.to_mesh(o.data);bm.free();o.data.update()
print('killed faces',len(kill),'verts',len(o.data.vertices))
