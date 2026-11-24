import numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
f=np.load(S+'/frame.npz'); c,n=f['c'],f['n']; a,b=f['a'],f['b']
A,B=np.load(S+'/grid.npy')
d=np.load(S+'/orig.npz'); t=BVHTree.FromPolygons(d['V'].tolist(),d['F'].tolist())
org=c+A.ravel()[:,None]*a+B.ravel()[:,None]*b+40*n
K=8; Hs=np.full((len(org),K),np.nan); dn=Vector(-n)
for i,o in enumerate(org):
    p=Vector(o); k=0; rem=90.0
    while k<K:
        h=t.ray_cast(p,dn,rem)
        if h[0] is None: break
        Hs[i,k]=(np.array(h[0])-c)@n; rem-=(h[0]-p).length+1e-4; p=h[0]+dn*1e-4; k+=1
np.save(S+'/Hmulti.npy',Hs.reshape(A.shape+(K,)))
