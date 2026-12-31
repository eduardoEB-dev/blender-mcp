# star map of the GLB's cleaner foot (viewer's left), seen from its own centre
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
g=np.load('glb.npz'); c,t=g['c'],g['t']; O=np.array([.010,-.225,.150])
k=(np.abs(c-O).max(1)<.32)[t].all(1); T=t[k]; u,i=np.unique(T,return_inverse=True); B=BVHTree.FromPolygons([Vector(x) for x in c[u]],i.reshape(-1,3).tolist())
nt,nf=450,900; th=(np.arange(nt)+.5)*np.pi/nt; f=np.arange(nf)*2*np.pi/nf   # polar axis = -Y (out of the sole)
D=np.stack([np.sin(th)[:,None]*np.cos(f),np.broadcast_to(-np.cos(th)[:,None],(nt,nf)),np.sin(th)[:,None]*np.sin(f)],-1); R=np.zeros((nt,nf))
for a in range(nt):
    for b in range(nf):
        h=B.ray_cast(Vector(O),Vector(D[a,b])); R[a,b]=h[3] if h[0] else np.nan
np.savez('foot.npz',R=R,D=D,O=O); print('@ ok',np.nanmin(R),np.nanmax(R))
