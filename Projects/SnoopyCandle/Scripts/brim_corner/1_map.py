# depth maps along E for original + every part. blender -b --python
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=np.array([424,-37,267.]); E=np.array([-.1,-.7,-.7]); E/=np.linalg.norm(E); X=np.cross([0,0,1.],E); X/=np.linalg.norm(X); Y=np.cross(E,X)
U=np.arange(-34,16.01,.15); V=np.arange(-14,42.01,.15); out=dict(P=P,E=E,X=X,Y=Y,U=U,V=V)
for k in("orig","hat","brim","cuff","head","earL"):
    d=np.load(f"n/{k}.npz"); c,t=d["c"],d["t"]; t=t[np.linalg.norm(c[t].mean(1)-P,axis=1)<60]; T=BVHTree.FromPolygons(c.tolist(),t.tolist()); R=np.full((len(U),len(V)),np.nan)
    for i,u in enumerate(U):
        for j,v in enumerate(V):
            h=T.ray_cast(Vector(P+X*u+Y*v+E*60),Vector(-E),110)[3]
            if h is not None: R[i,j]=60-h
    out[k]=R
np.savez("cr/map.npz",**out); print("[ ok",X,Y)
