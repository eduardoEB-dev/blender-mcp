import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
l=np.load("b6/line.npz"); th=np.arange(236.5,378.51,.1); S=l["S"]; R={}
for k,f,z_ in(("H","u10/hat.npz","zn"),("O","n/orig.npz","zo")):
    zl=np.interp(th,l["T"],l[z_]); d=np.load(f); c,t=d["c"],d["t"]; q=c[t]; t=t[(q[:,:,2].max(1)>270)&(q[:,:,2].min(1)<300)]; u,i=np.unique(t,return_inverse=True); B=BVHTree.FromPolygons(c[u].tolist(),i.reshape(-1,3).tolist()); H=np.full((len(th),len(S)),np.nan)
    for a,x in enumerate(np.radians(th)):
        v=Vector((np.cos(x),np.sin(x),0))
        for b,s in enumerate(S):
            h=B.ray_cast(Vector((460,0,zl[a]+s))+v*110,-v,75)[0]
            if h: H[a,b]=np.hypot(h.x-460,h.y)
    R[k]=H; R["z"+k]=zl
np.savez("b6/s.npz",th=th,S=S,**R)
