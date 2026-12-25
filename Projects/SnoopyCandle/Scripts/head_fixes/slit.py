import sys; sys.path.insert(0,"insp"); from common import *
# narrow voids inside a part: ray OUTWARD from surface that re-enters the same part within 0.3 mm
rng=np.random.default_rng(1)
for k in sys.argv[sys.argv.index("--")+1:]:
    d=np.load(f"insp/{k}.npz") if k!="earR" else np.load("e7/ear/ER.npz"); c,t=d["c"],d["t"]; n=np.cross(c[t[:,1]]-c[t[:,0]],c[t[:,2]]-c[t[:,0]]); A=np.linalg.norm(n,axis=1)/2; T=BVHTree.FromPolygons(c.tolist(),t.tolist()); i=rng.choice(len(t),60000,p=A/A.sum()); w=rng.dirichlet((1,1,1),60000); P=(c[t[i]]*w[:,:,None]).sum(1); N=n[i]/(2*A[i][:,None]); R=[]
    for p,q in zip(P,N):
        h=T.ray_cast(Vector(p+q*.0005),Vector(q),.3)
        if h[0] and h[1].dot(Vector(q))<-.5: R.append((*p,h[3]))
    R=np.array(R).reshape(-1,4); print("[",k,"slit area mm2",round(len(R)/60000*A.sum(),1))
    if len(R)>5: print("[    box",R[:,:3].min(0).round(1),R[:,:3].max(0).round(1),"width p5/50/95",np.percentile(R[:,3],[5,50,95]).round(3))
