import bpy, bmesh
o=bpy.data.objects['TMP_HoodShell']; bm=bmesh.new(); bm.from_mesh(o.data)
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
bm.to_mesh(o.data); bad=sum(1 for e in bm.edges if len(e.link_faces)!=2); vol=bm.calc_volume()*183.54**3/1000; bm.free()
print('removed',[len(c) for c in comps[:-1]],'verts',len(o.data.vertices),'bad',bad,'vol',round(vol,2))
