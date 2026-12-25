import bpy,numpy as np,struct
P={"Body":"V5_Body","Tail":"V5_PlushTail","Head":"V5_Head","Peg":"V5_NeckPeg"}
for k,n in P.items():
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); np.savez(k+".npz",c=c,t=t)
    v=c[t]; fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); a=np.linalg.norm(fn,axis=1)/2; u=fn/np.maximum(2*a,1e-12)[:,None]
    # largest flat faces: bin by direction, then by plane offset
    q=np.round(u*50).astype(int); K,inv=np.unique(q,axis=0,return_inverse=True); s=np.bincount(inv.ravel(),a); out=[]
    for i in np.argsort(-s)[:4]:
        f=inv.ravel()==i; d=(v[f].mean(1)*K[i]/50).sum(1); h,e=np.histogram(d,np.arange(d.min()-.05,d.max()+.1,.1),weights=a[f]); out.append((tuple((K[i]/50).round(2)),round(h.max())))
    print("[",k,"tris",len(t),"modifiers",[x.type for x in o.modifiers],"size",(c.max(0)-c.min(0)).round(1),"flat",out)
