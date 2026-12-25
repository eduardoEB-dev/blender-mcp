"""radial height maps r(th,z) of hat + original, band line zone, whole turn"""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
TH=np.arange(0,360,.25); Z=np.arange(272.,300.01,.15); R={}
for k,f in dict(hat="u10/hat.npz",cuff="u10/cuff.npz",orig="n/orig.npz").items():
    d=np.load(f); c,t=d["c"],d["t"]; q=c[t]; t=t[(q[:,:,2].max(1)>271)&(q[:,:,2].min(1)<301)]; u,i=np.unique(t,return_inverse=True); T=BVHTree.FromPolygons(c[u].tolist(),i.reshape(-1,3).tolist()); H=np.full((len(TH),len(Z)),np.nan)
    for a,th in enumerate(np.radians(TH)):
        v=Vector((np.cos(th),np.sin(th),0))
        for b,z in enumerate(Z):
            h=T.ray_cast(Vector((460,0,z+1e-4))+v*110,-v,75)[0]
            if h: H[a,b]=np.hypot(h.x-460,h.y)
    R[k]=H
np.savez("b6/h.npz",TH=TH,Z=Z,**R)
