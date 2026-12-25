import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D={}
for k in("head","body"):
    f=np.load(f"insp/{k}.npz"); c,t=f["c"],f["t"]; q=c[t]; t=t[(q[:,:,2].max(1)>158)&(q[:,:,2].min(1)<186)&(q[:,:,1].min(1)<25)]; D[k]=BVHTree.FromPolygons(c.tolist(),t.tolist())
TH=np.radians(np.arange(180,360.01,.25)); Z=np.arange(162,182,.1); R={k:np.full((len(TH),len(Z)),np.nan) for k in D}
for i,a in enumerate(TH):
    u=np.array([np.cos(a),np.sin(a),0])
    for j,z in enumerate(Z):
        for k in D:
            p=D[k].ray_cast(Vector(np.array([460,0,z])+u*100),Vector(-u),80)[0]
            if p: R[k][i,j]=np.hypot(p.x-460,p.y)
np.savez("fix/nk.npz",TH=TH,Z=Z,**R); print("[ ok")
