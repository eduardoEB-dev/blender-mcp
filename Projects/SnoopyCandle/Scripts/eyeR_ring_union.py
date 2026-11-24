import bpy,bmesh,numpy as np
from mathutils import Matrix
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
r=np.load(S+r"\ringbuild.npz"); T,B=r['top'],r['bot']; K,N=T.shape[:2]
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
V=np.vstack([T.reshape(-1,3),B.reshape(-1,3)]); V=(Minv[:3,:3]@V.T).T+Minv[:3,3]
ti=lambda k,i: k*N+i%N; bi=lambda k,i: K*N+k*N+i%N
F=[]
for i in range(N):
    for k in range(K-1):
        F.append([ti(k,i),ti(k,i+1),ti(k+1,i+1),ti(k+1,i)])
        F.append([bi(k,i),bi(k+1,i),bi(k+1,i+1),bi(k,i+1)])
    F.append([ti(K-1,i),ti(K-1,i+1),bi(K-1,i+1),bi(K-1,i)])   # inner wall
    F.append([ti(0,i),bi(0,i),bi(0,i+1),ti(0,i+1)])             # outer wall
me=bpy.data.meshes.new('_ringR'); me.from_pydata(V.tolist(),[],F)
q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces); bmesh.ops.triangulate(q,faces=q.faces)
print('ring bad',sum(1 for e in q.edges if not e.is_manifold),'vol %.2f'%(q.calc_volume(signed=True)*231.66612**3)); q.to_mesh(me); q.free()
bs=bpy.data.objects['EyeR_black_Smooth']
ro=bpy.data.objects.new('_ringR',me); bs.users_collection[0].objects.link(ro); ro.matrix_world=bs.matrix_world
md=bs.modifiers.new('u','BOOLEAN'); md.operation='UNION'; md.object=ro; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(bs.evaluated_get(dg))
bs.modifiers.clear(); old=bs.data; bs.data=new; assert bs.data==new; bpy.data.meshes.remove(old); new.name='EyeR_black_Smooth'
bpy.data.objects.remove(ro); bpy.data.meshes.remove(me)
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
parts.sort(key=len,reverse=True); bmesh.ops.delete(q,geom=[v for c in parts[1:] for v in c],context='VERTS')
print('islands',[len(c) for c in parts][:4],'bad',sum(1 for e in q.edges if not e.is_manifold),'vol %.1f'%(q.calc_volume(signed=True)*231.66612**3))
q.to_mesh(new); q.free()
