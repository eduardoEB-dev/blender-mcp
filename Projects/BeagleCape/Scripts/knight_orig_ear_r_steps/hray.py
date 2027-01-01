import numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S,HN=sys.argv[sys.argv.index('--')+1:]
c=np.array([214.83,25.44,119.95]); n=np.array([0.947,0.224,0.23]); n/=np.linalg.norm(n)
a=np.cross(n,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,n)
np.savez(S+'/frame.npz',c=c,n=n,a=a,b=b)
g=np.arange(-22,22.01,0.25); A,B=np.meshgrid(g,g); np.save(S+'/grid.npy',np.stack([A,B]))
org=c+A.ravel()[:,None]*a+B.ravel()[:,None]*b+40*n
for fn,kv,kf,out in [(S+'/orig.npz','V','F','HO.npy'),(HN,'v','t','HH.npy')]:
    d=np.load(fn); t=BVHTree.FromPolygons(d[kv].tolist(),d[kf].tolist())
    H=np.full(len(org),np.nan); dn=Vector(-n)
    for i,o in enumerate(org):
        hit=t.ray_cast(Vector(o),dn,80)
        if hit[0] is not None: H[i]=(np.array(hit[0])-c)@n
    np.save(S+'/'+out,H.reshape(A.shape)); print(out,np.isnan(H).sum())
