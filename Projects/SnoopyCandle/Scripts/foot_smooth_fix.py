# Post-fix Smooth Surface previews of feet: drop tiny remesh flakes, clamp sole verts below original foot zmin onto it (flat bed contact).
import bpy, bmesh
for n in ('PlushFootL','PlushFootR'):
    src=bpy.data.objects[n]; o=bpy.data.objects[n+'_Smooth']; M=o.matrix_world; Mi=M.inverted()
    z0=min((src.matrix_world@v.co).z for v in src.data.vertices)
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
    bmesh.ops.delete(bm,geom=[f for g in gs[1:] for f in g],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    k=0
    for v in bm.verts:
        w=M@v.co
        if w.z<z0: w.z=z0; v.co=Mi@w; k+=1
    bad=sum(not e.is_manifold for e in bm.edges)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    print(n,'dropped islands',len(gs)-1,'clamped',k,'bad',bad,'z0',round(z0,3))
