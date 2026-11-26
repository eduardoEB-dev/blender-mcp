import numpy as np
from collections import defaultdict
SD='G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
def load_head(tri=True, apply_move=True):
    D=np.load(SD+'parts2.npz'); V=D['v0']; ls,lt,lv=D['ls0'],D['lt0'],D['lv0']
    if tri:
        H=np.load(SD+'head_tri.npz'); assert np.allclose(H['v'],V); ls,lt,lv=H['ls'],H['lt'],H['lv']
    import os
    if apply_move and os.environ.get('UE_RIMMOVE'):
        Mv=np.load(SD+os.environ['UE_RIMMOVE']); V=V.copy(); V[Mv['idx']]=Mv['pos']
    PL=[lv[s:s+t] for s,t in zip(ls,lt)]
    return D,V,PL
def frame():
    F=np.load(SD+'frame2.npz'); return [F[k] for k in 'c0 ax b1 b2 R'.split()]
def polar(X,c0,ax,b1,b2,R):
    nb=len(R); Y=X-c0; th=np.degrees(np.arctan2(Y@b2,Y@b1)); r=np.hypot(Y@b1,Y@b2)
    tb=(th+180)/360*nb-0.5; i0=np.floor(tb).astype(int); w=tb-i0
    Rt=R[i0%nb]*(1-w)+R[(i0+1)%nb]*w
    return th,r-Rt,Y@ax,Rt
def Rof(th,R):
    nb=len(R); tb=(np.asarray(th)+180)/360*nb-0.5; i0=np.floor(tb).astype(int); w=tb-i0
    return R[i0%nb]*(1-w)+R[(i0+1)%nb]*w
def pnormal(V,f):
    p=V[f]; c=p.mean(0); n=np.zeros(3)
    for k in range(len(f)): n+=np.cross(p[k]-c,p[(k+1)%len(f)]-c)
    return n/max(np.linalg.norm(n),1e-12)
def edges_of(PL,idx):
    E=defaultdict(list)
    for i in idx:
        f=PL[i]
        for k in range(len(f)):
            a,b=int(f[k]),int(f[(k+1)%len(f)]); E[(min(a,b),max(a,b))].append(i)
    return E

def earclip(P):
    # P: (n,2) simple polygon; returns list of index triples. Falls back to fan.
    n=len(P); idx=list(range(n))
    area=0.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); sg=1 if area>0 else -1
    tris=[]; guard=0
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    while len(idx)>3 and guard<10*n*n:
        guard+=1; m=len(idx); found=False
        best=None
        for k in range(m):
            i0,i1,i2=idx[k-1],idx[k],idx[(k+1)%m]
            c=cross(P[i0],P[i1],P[i2])*sg
            if c<=1e-14: continue
            ok=True
            for j in idx:
                if j in (i0,i1,i2): continue
                p=P[j]
                if cross(P[i0],P[i1],p)*sg>=0 and cross(P[i1],P[i2],p)*sg>=0 and cross(P[i2],P[i0],p)*sg>=0: ok=False; break
            if ok:
                # prefer the fattest ear
                a=np.linalg.norm(P[i0]-P[i1]);b=np.linalg.norm(P[i1]-P[i2]);cc=np.linalg.norm(P[i2]-P[i0])
                q=c/max(a*a+b*b+cc*cc,1e-18)
                if best is None or q>best[0]: best=(q,k)
        if best is None: return None
        k=best[1]; i0,i1,i2=idx[k-1],idx[k],idx[(k+1)%len(idx)]; tris.append((i0,i1,i2)); idx.pop(k)
    tris.append(tuple(idx)); return tris

def triangulate_polys(V,PL,idx):
    """returns TL (list of tri vertex triples), own (orig poly index), nfail"""
    TL=[];own=[];fail=0
    for i in idx:
        f=np.asarray(PL[i])
        if len(f)==3: TL.append(tuple(int(x) for x in f)); own.append(i); continue
        n=pnormal(V,f); a=np.cross(n,[1,0,0]); a=a if np.linalg.norm(a)>0.1 else np.cross(n,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(n,a)
        P=np.c_[V[f]@a,V[f]@b]; t=earclip(P)
        if t is None: fail+=1; t=[(0,k,k+1) for k in range(1,len(f)-1)]
        for x in t: TL.append(tuple(int(f[j]) for j in x)); own.append(i)
    return TL,own,fail
