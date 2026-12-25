import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D={}
for k in("head","body"):
    f=np.load(f"insp/{k}.npz"); c,t=f["c"],f["t"]; q=c[t]; lo,hi=(160,192) if k=="head" else (150,215); t=t[(q[:,:,2].max(1)>lo)&(q[:,:,2].min(1)<hi+60)]; D[k]=BVHTree.FromPolygons(c.tolist(),t.tolist())
X=np.arange(395,532,.5); Y=np.arange(-72,72,.5); h=np.full((len(X),len(Y)),np.nan); b=h.copy()
for i,x in enumerate(X):
    for j,y in enumerate(Y):
        p=D["head"].ray_cast(Vector((x,y,140)),Vector((0,0,1)),90)[0]; h[i,j]=p.z if p else np.nan
        if p: 
            q=D["body"].ray_cast(Vector((x,y,p.z+.6)),Vector((0,0,-1)),60)[0]; b[i,j]=q.z if q else np.nan
np.savez("fix/um.npz",X=X,Y=Y,h=h,b=b); print("[ ok")
