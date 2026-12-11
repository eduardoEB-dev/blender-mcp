import bpy, bmesh, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:/Blender/blender-mcp/Projects/NewCupProject/GrinchCup/mergedWithText.stl")
o=bpy.context.selected_objects[0]; me=o.data
vs=[v.co for v in me.vertices]
mn=[min(v[i] for v in vs) for i in range(3)]; mx=[max(v[i] for v in vs) for i in range(3)]
print("faces",len(me.polygons),"min",[round(x,3) for x in mn],"max",[round(x,3) for x in mx])
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
# loose shells
seen=set(); shells=[]
for v0 in bm.verts:
    if v0.index in seen: continue
    st=[v0]; seen.add(v0.index); sh=[]
    while st:
        v=st.pop(); sh.append(v)
        for e in v.link_edges:
            w=e.other_vert(v)
            if w.index not in seen: seen.add(w.index); st.append(w)
    shells.append(sh)
print("shells",len(shells))
for sh in sorted(shells,key=len,reverse=True)[:40]:
    c=[v.co for v in sh]
    b=[(round(min(p[i] for p in c),2),round(max(p[i] for p in c),2)) for i in range(3)]
    print(len(sh), b)
