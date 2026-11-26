# Live Blender: remove loose shells < 20 verts (zero-volume Boolean debris) from the recut dup. NEVER saves.
import bpy, bmesh
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data); seen = set(); kill = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; seen.add(v.index); comp = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y); comp.append(y)
    if len(comp) < 20: kill += comp; print('debris shell', len(comp), 'verts at', tuple(round(c, 2) for c in comp[0].co))
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(D.data); D.data.update(); bm.free()
print('removed verts', len(kill), '| dup verts', len(D.data.vertices), 'faces', len(D.data.polygons))
