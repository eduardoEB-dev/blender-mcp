# READ-ONLY: shells of trial cut mesh + original head volume
import bpy, bmesh
me = bpy.data.meshes['_TMP_TRY_cut']; bm = bmesh.new(); bm.from_mesh(me); seen = set(); out = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; seen.add(v.index); comp = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y); comp.append(y)
    out.append(comp)
for c in sorted(out, key=len, reverse=True):
    xs = [v.co for v in c]; lo = [round(min(p[i] for p in xs), 2) for i in range(3)]; hi = [round(max(p[i] for p in xs), 2) for i in range(3)]
    fs = set(f for v in c for f in v.link_faces); vol = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in fs) / 3
    print('shell verts %d faces %d vol %.3f bb %s %s' % (len(c), len(fs), vol, lo, hi))
bm.free()
for n in ['_TMP_Head_V5SmoothEyes_NoseRelief']:
    b = bmesh.new(); b.from_mesh(bpy.data.objects[n].data); print(n, 'vol %.1f' % b.calc_volume(signed=True)); b.free()
