# Drop zero-volume sliver shells from PlushDog (left by arm_top_plug unions). Keeps largest shell.
import bpy, bmesh
o=bpy.data.objects['PlushDog']
bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set(); gs=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    gs.append(g)
gs.sort(key=len,reverse=True)
bmesh.ops.delete(bm,geom=[f for g in gs[1:] for f in g],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bad=sum(not e.is_manifold for e in bm.edges); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_mainfile(); print('dropped',len(gs)-1,'bad',bad,'v',len(o.data.vertices))
