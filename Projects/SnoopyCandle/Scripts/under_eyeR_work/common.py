import numpy as np
from collections import defaultdict
SD=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
a=np.array([0,-0.913,0.407]);a/=np.linalg.norm(a)
e1=np.array([1.,0,0]); e2=np.cross(a,e1); e2=-e2 if e2[2]<0 else e2
P=lambda X: np.stack([X@e1,X@e2],-1)
def load(fn='parts.npz'):
    D=np.load(SD+fn,allow_pickle=True); return D
def tris(F):
    tri=[];own=[]
    for i,f in enumerate(F):
        f=f[f>=0]
        for k in range(1,len(f)-1): tri.append([f[0],f[k],f[k+1]]); own.append(i)
    return np.array(tri),np.array(own)
def tmetrics(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ar=np.linalg.norm(n,axis=1)/2; nn=n/np.maximum(2*ar,1e-12)[:,None]
    return nn,ar
def dihedral(T,nn,sel):
    ed=defaultdict(list)
    for t in np.nonzero(sel)[0]:
        x=T[t]
        for k in range(3): ed[tuple(sorted((x[k],x[(k+1)%3])))].append(t)
    mx=np.zeros(len(T))
    for e,ts in ed.items():
        if len(ts)==2:
            ang=np.degrees(np.arccos(np.clip(nn[ts[0]]@nn[ts[1]],-1,1))); mx[ts[0]]=max(mx[ts[0]],ang); mx[ts[1]]=max(mx[ts[1]],ang)
    return mx
def eyeframe(EV):
    c=EV.mean(0); u,s,vt=np.linalg.svd(EV-c,full_matrices=False); ax=vt[2]
    if ax@np.array([0,-1,0.3])<0: ax=-ax
    b1=np.cross([0,0,1.],ax); b1/=np.linalg.norm(b1); b2=np.cross(ax,b1)  # b1 ~ +x horizontal, b2 ~ up
    return c,ax,b1,b2
def section(V,T,o,dn,pn):
    # plane through o, normal pn; return segments in coords (r along dn, h along ax provided later)
    s=(V-o)@pn; ST=s[T]; segs=[]
    for k in np.nonzero((ST.min(1)<0)&(ST.max(1)>0))[0]:
        t=T[k]; pts=[]
        for i in range(3):
            a_,b_=t[i],t[(i+1)%3]
            if (s[a_]<0)!=(s[b_]<0):
                w=s[a_]/(s[a_]-s[b_]); pts.append(V[a_]+(V[b_]-V[a_])*w)
        if len(pts)==2: segs.append((pts[0],pts[1],k))
    return segs
def eyepolar(EVall,c0,ax,b1,b2,nb=720):
    # outer projected radius of eye assembly per theta bin
    X=EVall-c0; th=np.degrees(np.arctan2(X@b2,X@b1)); r=np.hypot(X@b1,X@b2)
    bins=np.floor((th+180)/360*nb).astype(int)%nb; R=np.zeros(nb)
    np.maximum.at(R,bins,r)
    # smooth tiny gaps
    for i in np.nonzero(R==0)[0]: R[i]=max(R[i-1],R[(i+1)%nb])
    return R
def topolar(X,c0,ax,b1,b2,R):
    nb=len(R); Y=X-c0; th=np.degrees(np.arctan2(Y@b2,Y@b1)); r=np.hypot(Y@b1,Y@b2)
    tb=(th+180)/360*nb-0.5; i0=np.floor(tb).astype(int); w=tb-i0
    Rt=R[i0%nb]*(1-w)+R[(i0+1)%nb]*w
    return th,r-Rt,Y@ax,r
