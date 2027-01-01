import numpy as np, sys
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/ear_final.npz'); V,F=d['V'],d['F']; nskin=int(d['nskin']); nS=int(d['nS'])
t=BVHTree.FromPolygons(V.tolist(),F.tolist()); pr=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
f=np.load(S+'/frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
pts=[]
for i,j in pr:
    pts+=[V[F[i]].mean(0),V[F[j]].mean(0)]
import os
old=np.load(S+'/excl.npy') if os.path.exists(S+'/excl.npy') else np.zeros((0,3))
np.save(S+'/excl.npy',np.r_[old,np.array(pts).reshape(-1,3)])
for i,j in pr:
    for k in (i,j):
        q=V[F[k]].mean(0)-c; print('P',k,'S' if nskin<=k<nskin+nS else ('skin' if k<nskin else 'strip'), np.round([q@a,q@b,q@n],2), 'edge', np.round(max(np.linalg.norm(V[F[k]][0]-V[F[k]][1]),np.linalg.norm(V[F[k]][1]-V[F[k]][2]),np.linalg.norm(V[F[k]][2]-V[F[k]][0])),2))
