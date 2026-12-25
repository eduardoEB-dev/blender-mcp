import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D={}
for k in "HOGB": f=np.load(f"front/{k}.npz"); D[k]=BVHTree.FromPolygons(f["c"].tolist(),f["t"].tolist())
C=np.array([460,0,0.])
def ray(k,p,d,L=200):
    q=D[k].ray_cast(Vector(p),Vector(d),L)[0]; return np.array(q) if q else np.full(3,np.nan)
TH=np.radians(np.arange(212,392.01,.25)); n=len(TH)
zh=np.arange(248,265.3,.1); hh=np.arange(0,14,.1)
RH=np.full((n,len(zh)),np.nan); RO=RH.copy(); RG=np.full((n,len(hh)),np.nan); RGO=RG.copy(); bt=np.full((n,5),np.nan); gb=bt.copy(); ot=np.full(n,np.nan); bu=bt.copy(); ht=bt.copy()
rr=[50,54,58,62,66]
for i,a in enumerate(TH):
    u=np.array([np.cos(a),np.sin(a),0])
    for j,r in enumerate(rr):
        p=C+u*r; 
        bt[i,j]=ray("B",p+[0,0,283],[0,0,-1])[2]; gb[i,j]=ray("G",p+[0,0,270.8],[0,0,1])[2]; bu[i,j]=ray("B",p+[0,0,250],[0,0,1])[2]
    for j,r in enumerate([48,49,50,51,52]): ht[i,j]=ray("H",C+u*r+[0,0,268],[0,0,-1],12)[2]
    for j,z in enumerate(zh):
        for k,R in(("H",RH),("O",RO)):
            p=ray(k,C+u*(66 if k=="H" else 60)+[0,0,z],-u); R[i,j]=np.hypot(p[0]-460,p[1])
    z0=ray("B",C+u*63+[0,0,283],[0,0,-1])[2]
    for j,h in enumerate(hh):
        for k,R in(("G",RG),("O",RGO)):
            p=ray(k,C+u*72+[0,0,z0+h],-u); R[i,j]=np.hypot(p[0]-460,p[1])
np.savez("front/map.npz",TH=TH,zh=zh,hh=hh,RH=RH,RO=RO,RG=RG,RGO=RGO,bt=bt,gb=gb,bu=bu,ht=ht); print("[ ok")
