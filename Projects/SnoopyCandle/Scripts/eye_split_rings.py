# Eye split step 2b (local): smooth outline rings (signed-distance contours) for each cutter mask.
# piece rings at sdf=0, grown rings at sdf=+CLR. Interior points for CDT. Writes eye_split_<E>_r.npz
import numpy as np, sys
from scipy import ndimage as nd
from skimage import measure
D=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"; CLR=0.12; SP=0.12
def sdf(mask,st):
    s=(nd.distance_transform_edt(~mask)-nd.distance_transform_edt(mask))*st
    return nd.gaussian_filter(s,1.5)
def ring(S,level,us,vs,st):
    cs=measure.find_contours(S,level); c=max(cs,key=len)
    uv=np.c_[us[0]+c[:,1]*st, vs[0]+c[:,0]*st]
    if np.allclose(uv[0],uv[-1]): uv=uv[:-1]
    for _ in range(4): uv=(np.roll(uv,1,0)+2*uv+np.roll(uv,-1,0))/4
    seg=np.linalg.norm(np.diff(np.vstack([uv,uv[:1]]),axis=0),axis=1); s=np.r_[0,np.cumsum(seg)]
    t=np.arange(0,s[-1],SP); x=np.interp(t,s,np.r_[uv[:,0],uv[0,0]]); y=np.interp(t,s,np.r_[uv[:,1],uv[0,1]])
    return np.c_[x,y]
for E in "LR":
    d=np.load(D+rf"\eye_split_{E}.npz"); m=np.load(D+rf"\eye_split_{E}_m.npz"); us,vs=d["us"],d["vs"]; st=us[1]-us[0]
    out={}
    for key in ("white","black"):
        S=sdf(m[key],st)
        for lvl,nm in ((0.0,key),(CLR,key+"_g")):
            r=ring(S,lvl,us,vs,st)
            UU,VV=np.meshgrid(us[::4],vs[::4]); inner=S[::4,::4]<lvl-0.25
            out[nm+"_ring"]=r; out[nm+"_in"]=np.c_[UU[inner],VV[inner]]
            print(E,nm,"ring pts",len(r),"len %.1f mm"%(len(r)*SP),"interior",inner.sum())
    np.savez(D+rf"\eye_split_{E}_r.npz",**out)
