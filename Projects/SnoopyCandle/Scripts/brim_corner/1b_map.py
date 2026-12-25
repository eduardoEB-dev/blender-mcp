# brim cross sections (polar about a moving centre) and hat wall (radial), ours + original
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T={}
for k in("orig","hat","brim","cuff"):
    d=np.load(f"n/{k}.npz"); c,t=d["c"],d["t"]; t=t[np.linalg.norm(c[t].mean(1)-[424,-45,275],axis=1)<65]; T[k]=BVHTree.FromPolygons(c.tolist(),t.tolist())
TH=np.arange(222,256.01,.25); PH=np.arange(-165,176,2.); rc=np.interp(TH,[222,228,231,235,240,256],[51,53.8,55.6,58,60.5,63]); out=dict(TH=TH,PH=PH,rc=rc)
for k in("orig","brim"):
    R=np.full((len(TH),len(PH)),np.nan)
    for i,a in enumerate(np.radians(TH)):
        u=np.array([np.cos(a),np.sin(a),0]); c=np.array([460,0,269.])+u*rc[i]
        for j,p in enumerate(np.radians(PH)):
            d=u*np.cos(p)+np.array([0,0,np.sin(p)]); h=T[k].ray_cast(Vector(c),Vector(d),40); 
            if h[0] and h[1].dot(Vector(d))>0: R[i,j]=h[3]
    out["b_"+k]=R
TW=np.arange(214,252.01,.2); ZW=np.arange(268,306,.2)
for k in("orig","hat","cuff"):
    R=np.full((len(TW),len(ZW)),np.nan)
    for i,a in enumerate(np.radians(TW)):
        u=np.array([np.cos(a),np.sin(a),0])
        for j,z in enumerate(ZW):
            h=T[k].ray_cast(Vector(np.array([460,0,z])+u*95),Vector(-u),50)[3]
            if h: R[i,j]=95-h
    out["w_"+k]=R
np.savez("cr/map2.npz",TW=TW,ZW=ZW,**out); print("[ ok")
