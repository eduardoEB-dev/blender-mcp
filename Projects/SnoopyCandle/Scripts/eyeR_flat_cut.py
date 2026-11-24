import bpy,bmesh,numpy as np
from mathutils import Vector as V2
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
bk=bpy.data.objects['EyeR_black']; assert bk.mode=='OBJECT'; col=bk.users_collection[0]
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
z=np.load(S+r"\rmpolys.npz"); polys=[z[k] for k in z.files]
cut=[]
for k,p in enumerate(polys):
    p=p[:-1] if np.allclose(p[0],p[-1]) else p; R=len(p)
    vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt([V2(tuple(q)) for q in p],[(i,(i+1)%R) for i in range(R)],[list(range(R))],1,1e-7)
    uv=np.array([tuple(q) for q in vo]); Nv=len(uv)
    ridx=np.zeros(R,int)
    for i,o in enumerate(ovo): ridx[o[0]]=i
    P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
    Vw=np.vstack([P2-5*n,P2+15*n]); Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
    F=[list(t) for t in fo]+[[i+Nv for i in t[::-1]] for t in fo]+[[ridx[i],ridx[(i+1)%R],ridx[(i+1)%R]+Nv,ridx[i]+Nv] for i in range(R)]
    me=bpy.data.meshes.new('_rm%d'%k); me.from_pydata(Vl.tolist(),[],F)
    q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(me); q.free()
    o=bpy.data.objects.new('_rm%d'%k,me); col.objects.link(o); o.matrix_world=bk.matrix_world; cut.append(o)
for o in cut:
    md=bk.modifiers.new('d','BOOLEAN'); md.operation='DIFFERENCE'; md.object=o; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(bk.evaluated_get(dg))
bk.modifiers.clear(); old=bk.data; bk.data=new; assert bk.data==new; bpy.data.meshes.remove(old); new.name='EyeR_black'
for o in cut: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
q=bmesh.new(); q.from_mesh(new); q.verts.ensure_lookup_table()
seen=set(); parts=[]
for v in q.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); cc=[v]
    while st:
        u=st.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w); cc.append(w)
    parts.append(cc)
parts.sort(key=len,reverse=True)
drop=[v for cc in parts[1:] if len(cc)<60 for v in cc]; bmesh.ops.delete(q,geom=drop,context='VERTS')
print('islands',[len(c) for c in parts][:5],'dropped',len(drop),'bad',sum(1 for e in q.edges if not e.is_manifold),'vol %.1f'%(q.calc_volume(signed=True)*231.66612**3))
q.to_mesh(new); q.free()
