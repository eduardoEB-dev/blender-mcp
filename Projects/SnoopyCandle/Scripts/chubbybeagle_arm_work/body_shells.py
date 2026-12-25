import bpy, bmesh
o=bpy.data.objects['PlushDog']; s3=o.matrix_world.to_scale()[0]**3; M=o.matrix_world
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
for g in gs:
    vol=sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in g)/3*s3
    c=M@(sum((f.calc_center_median() for f in g),__import__('mathutils').Vector())/len(g))
    print(len(g),'faces vol',round(vol,2),'at',tuple(round(x,1) for x in c))
bm.free()
