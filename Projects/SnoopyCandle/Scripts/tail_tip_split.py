# After feet_plane_cut.py: tail tip below z45 ended up as loose shell in PlushFeet -> own object PlushTailTip (same transform).
import bpy, bmesh
o=bpy.data.objects['PlushFeet']; M=o.matrix_world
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
gs.sort(key=len,reverse=True); assert len(gs)==2
small=set(f.index for f in gs[1])
bt=bm.copy(); bt.faces.ensure_lookup_table()
bmesh.ops.delete(bt,geom=[f for f in bt.faces if f.index not in small],context='FACES'); bmesh.ops.delete(bt,geom=[v for v in bt.verts if not v.link_faces],context='VERTS')
bmesh.ops.delete(bm,geom=list(gs[1]),context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(o.data); bm.free(); o.data.update()
me=bpy.data.meshes.new('PlushTailTip'); bt.to_mesh(me); bt.free()
t=bpy.data.objects.new('PlushTailTip',me)
for c in o.users_collection: c.objects.link(t)
t.matrix_world=M; t['foot_cut']=o['foot_cut']
print('feet v',len(o.data.vertices),'tip v',len(me.vertices))
bpy.ops.wm.save_mainfile()
