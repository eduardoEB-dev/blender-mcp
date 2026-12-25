import sys; sys.path.insert(0,"insp"); from common import *
# wall thickness: ray inward from area-weighted samples; cluster places < 0.8 mm
rng=np.random.default_rng(0)
for k in sys.argv[sys.argv.index("--")+1:]:
    o=O[k]; m=o.data; M=np.array(o.matrix_world); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    n=np.cross(c[t[:,1]]-c[t[:,0]],c[t[:,2]]-c[t[:,0]]); A=np.linalg.norm(n,axis=1)/2; T=BVHTree.FromPolygons(c.tolist(),t.tolist()); i=rng.choice(len(t),60000,p=A/A.sum()); w=rng.dirichlet((1,1,1),60000); P=(c[t[i]]*w[:,:,None]).sum(1); N=n[i]/(2*A[i][:,None]); R=[]
    for p,q in zip(P,N):
        h=T.ray_cast(Vector(p-q*.004),Vector(-q),3.)
        if h[0] and h[1].dot(Vector(q))<-.3 and h[3]<.8: R.append((*p,h[3]))
    R=np.array(R).reshape(-1,4); print("[",k,"area mm2 thinner .8:",round(len(R)/60000*A.sum(),1),"<.4:",round((R[:,3]<.4).sum()/60000*A.sum(),1))
    left=R
    for _ in range(7):
        if len(left)<3: break
        g=np.linalg.norm(left[:,None,:3]-left[None,:,:3],axis=2)<6 if len(left)<4000 else np.linalg.norm(left[:300,None,:3]-left[None,:,:3],axis=2)<6; a=g.sum(1).argmax(); q=g[a]; print("[     near",left[q,:3].mean(0).round(1).tolist(),"~mm2",round(q.sum()/60000*A.sum(),1),"thick min/med",left[q,3].min().round(2),np.median(left[q,3]).round(2)); left=left[~q]
