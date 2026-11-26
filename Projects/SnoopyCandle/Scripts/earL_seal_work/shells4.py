import bpy, bmesh
from mathutils import Vector
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized()
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['_TMP_CUT_EarL_v4'].data); seen = set(); out = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); comp = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); comp.append(y)
    fs = set(f for x in comp for f in x.link_faces); vol = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in fs) / 3
    out.append((len(comp), vol, [round(min(x.co[i] for x in comp), 2) for i in range(3)], [round(max(x.co[i] for x in comp), 2) for i in range(3)], round(max(x.co.dot(N0) for x in comp), 3)))
for o in sorted(out, reverse=True): print(o)
bm.free()
