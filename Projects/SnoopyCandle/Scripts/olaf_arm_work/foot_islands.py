import bpy, bmesh, numpy as np
for n in ('PlushFootL','PlushFootR','PlushFootL_Smooth','PlushFootR_Smooth'):
    o=bpy.data.objects[n]; M=o.matrix_world; s3=M.to_scale()[0]**3
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(M); bm.faces.ensure_lookup_table()
    seen=set(); gs=[]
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
    info=[(len(g),round(sum(f.calc_area() for f in g),1)) for g in gs]
    z0=min(v.co.z for v in bm.verts)
    flat=sum(f.calc_area() for f in bm.faces if f.normal.z<-0.99 and f.calc_center_median().z<z0+0.3)
    print(n,'islands (faces,area)',info[:8],'zmin',round(z0,2),'flat sole mm2',round(flat))
    bm.free()
