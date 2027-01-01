import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=r'C:\Users\eduar\AppData\Local\Temp\hood'
d=np.load(S+'/orig.npz'); V,F=d['V'],d['F']
outer=np.load(S+'/outerf.npy')
T=V[F]; C=T.mean(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
bvh=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
idx=np.where(outer&(C[:,2]>86))[0]
rng=np.random.default_rng(1)
hitd=np.full((len(idx),5),1e9)
dirs=[N[idx]]
for k in range(4):
    r=rng.normal(size=(len(idx),3)); r-= (r*N[idx]).sum(1)[:,None]*N[idx]; r/=np.linalg.norm(r,axis=1)[:,None]
    dd=N[idx]+0.5*r; dd/=np.linalg.norm(dd,axis=1)[:,None]; dirs.append(dd)
for k,D in enumerate(dirs):
    for j,i in enumerate(idx):
        o=C[i]+N[i]*0.02
        h=bvh.ray_cast(Vector(o),Vector(D[j]),300)
        if h[0] is not None: hitd[j,k]=h[3]
np.savez(S+'/rays.npz',idx=idx,hitd=hitd)
print(len(idx))
