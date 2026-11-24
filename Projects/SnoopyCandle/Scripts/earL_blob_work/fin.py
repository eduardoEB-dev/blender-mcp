import bpy, bmesh
d=bpy.data.objects['PlushDog']; assert d.mode!='EDIT'
bm=bmesh.new(); bm.from_mesh(d.data); bm.verts.ensure_lookup_table(); seen=set(); sh=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); c=[]
    while st:
        x=st.pop(); c.append(x)
        for ed in x.link_edges:
            y=ed.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    sh.append(c)
sh.sort(key=len); kill=[v for c in sh[:-1] for v in c]
bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(d.data)
bad=sum(not e.is_manifold for e in bm.edges); n=len(bm.verts); bm.free(); d.data.update()
bpy.ops.wm.save_mainfile()
print('dropped',len(kill),'verts',n,'bad',bad,'saved',bpy.data.filepath)
