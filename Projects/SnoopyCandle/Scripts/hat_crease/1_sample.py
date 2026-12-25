"""height maps y(x,z) seen from the front (-y): python 1_sample.py  (cwd = work folder, blender -b --python)"""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
X=np.arange(417.,436.01,.1); Z=np.arange(266.,306.01,.1); R={}
for k,f in dict(hat="u2/hat.npz",brim="u2/brim.npz",cuff="u2/cuff.npz",orig="n/orig.npz").items():
    d=np.load(f); c,t=d["c"],d["t"]; q=c[t]; t=t[(q[:,:,0].max(1)>416)&(q[:,:,0].min(1)<437)&(q[:,:,2].max(1)>265)&(q[:,:,2].min(1)<307)&(q[:,:,1].min(1)<-25)]; u,i=np.unique(t,return_inverse=True)
    T=BVHTree.FromPolygons(c[u].tolist(),i.reshape(-1,3).tolist()); H=np.full((len(X),len(Z)),np.nan)
    for a,x in enumerate(X):
        for b,z in enumerate(Z):
            h=T.ray_cast(Vector((x+1e-4,-100,z+1e-4)),Vector((0,1,0)),75)[0]
            if h: H[a,b]=h.y
    R[k]=H
np.savez("c5/h.npz",X=X,Z=Z,**R)
