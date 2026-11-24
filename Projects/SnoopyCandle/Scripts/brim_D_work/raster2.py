import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=np.load(r"__A1__"); v=d["v"]; t=d["f"]
bvh=BVHTree.FromPolygons(v.tolist(),t.tolist())
ST=0.25; xs=np.arange(185,350,ST); ys=np.arange(-110,40,ST)
T=np.full((len(ys),len(xs)),np.nan); Bt=T.copy()
dn=Vector((0,0,-1)); up=Vector((0,0,1))
for j,y in enumerate(ys):
    for i,x in enumerate(xs):
        h=bvh.ray_cast(Vector((x,y,320.0)),dn)
        if h[0] is None: continue
        T[j,i]=h[0].z
        g=bvh.ray_cast(Vector((x,y,230.0)),up)
        if g[0] is not None: Bt[j,i]=g[0].z
np.savez(r"__A0__",T=T,B=Bt,xs=xs,ys=ys); print("ok",np.isfinite(T).sum())
