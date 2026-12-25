import bpy, bmesh, numpy as np
o=bpy.data.objects['PlushFeet']; M=o.matrix_world; s3=M.to_scale()[0]**3
bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(M); bm.faces.ensure_lookup_table(); seen=set(); gs=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    gs.append(g)
for g in sorted(gs,key=len,reverse=True):
    v=np.array([vv.co for f in g for vv in f.verts]); 
    vol=sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in g)/3
    print('shell faces',len(g),'vol',round(vol,1),'min',v.min(0).round(1),'max',v.max(0).round(1))
# tail on body: z range of body tail region (y>40)
D=bpy.data.objects['PlushDog']; v=np.array([D.matrix_world@x.co for x in D.data.vertices]); m=v[:,1]>55
print('body y>55 z',v[m][:,2].min().round(1),v[m][:,2].max().round(1),'y max',v[:,1].max().round(1))
