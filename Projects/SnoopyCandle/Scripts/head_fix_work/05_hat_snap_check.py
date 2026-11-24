import bpy, bmesh
o=bpy.data.objects['_SC_Rest_Rebuild']; M=o.matrix_world; Mi=M.inverted()
ed=o.mode=='EDIT'; print('mode',o.mode, bpy.context.active_object.name)
bm=bmesh.from_edit_mesh(o.data) if ed else bmesh.new()
if not ed: bm.from_mesh(o.data)
Z=264.98076293945312
low=[v for v in bm.verts if (M@v.co).z<Z]
for v in low:
    w=M@v.co; w.z=Z; v.co=Mi@w
bv={v for e in bm.edges if e.is_boundary for v in e.verts}
off=[v for v in bv if abs((M@v.co).z-Z)>0.002]
# loops
seen=set(); loops=0
for v in bv:
    if v in seen: continue
    loops+=1; st=[v]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x)
        st+= [e.other_vert(x) for e in x.link_edges if e.is_boundary]
(bmesh.update_edit_mesh(o.data) if ed else (bm.to_mesh(o.data), o.data.update()))
print('snapped',len(low),'boundary verts',len(bv),'off-plane',len(off),'loops',loops, 'scale',tuple(round(s,3) for s in o.scale))
