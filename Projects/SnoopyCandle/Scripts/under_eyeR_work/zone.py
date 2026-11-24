# pure numpy: zone selection + boundary loops. Works in Blender's python and locally.
import numpy as np
from collections import defaultdict
TH0,TH1,THF=-158.,-55.,8.     # core theta range, fade width (deg) -> zone outer radius tapers to 0 at ends
RHO_OUT=3.5; WALL_RHO=0.6
def polar(X,c0,ax,b1,b2,R):
    nb=len(R); Y=X-c0; th=np.degrees(np.arctan2(Y@b2,Y@b1)); r=np.hypot(Y@b1,Y@b2)
    tb=(th+180)/360*nb-0.5; i0=np.floor(tb).astype(int); w=tb-i0
    Rt=R[i0%nb]*(1-w)+R[(i0+1)%nb]*w
    return th,r-Rt,Y@ax
def rho_out(th):
    # full RHO_OUT in core, smooth taper to 0.4 at TH0-THF / TH1+THF
    t=np.clip(np.minimum((th-(TH0-THF))/THF,((TH1+THF)-th)/THF),0,1); s=t*t*(3-2*t)
    return np.where((th>TH0-THF)&(th<TH1+THF),0.4+(RHO_OUT-0.4)*s,-9)
def polys(Fp):
    return [f[f>=0] for f in Fp]
def pnormals(V,PL):
    N=np.zeros((len(PL),3))
    for i,f in enumerate(PL):
        p=V[f]; c=p.mean(0); n=np.zeros(3)
        for k in range(len(f)): n+=np.cross(p[k]-c,p[(k+1)%len(f)]-c)
        N[i]=n/max(np.linalg.norm(n),1e-12)
    return N
def select(V,PL,N,c0,ax,b1,b2,R,local=None):
    th,rho,h=polar(V,c0,ax,b1,b2,R)
    ro=rho_out(th)
    okv=(rho<ro)&(rho>-0.8)&(np.abs(h)<9)
    idx=np.arange(len(PL)) if local is None else np.asarray(local)
    E=defaultdict(list); ci=[]
    for i in idx:
        f=PL[i]
        if not okv[f].all(): continue
        if abs(N[i]@ax)<0.5 and rho[f].max()<WALL_RHO: continue   # wall
        ci.append(i)
        for k in range(len(f)):
            a,b=f[k],f[(k+1)%len(f)]; E[(min(a,b),max(a,b))].append(i)
    seed=[i for i in ci if N[i]@ax>0.5 and 1.2<rho[PL[i]].mean()<ro[PL[i]].mean()-0.3]
    nb=defaultdict(list)
    for fs in E.values():
        if len(fs)==2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    Z=set(seed); st=list(seed)
    while st:
        i=st.pop()
        for j in nb[i]:
            if j not in Z: Z.add(j); st.append(j)
    return np.array(sorted(Z)),th,rho,h
def boundary_loops(PL,Z):
    cnt=defaultdict(int); dire={}
    for i in Z:
        f=PL[i]
        for k in range(len(f)):
            a,b=f[k],f[(k+1)%len(f)]; key=(min(a,b),max(a,b)); cnt[key]+=1; dire[key]=(a,b)
    be=[dire[k] for k,c in cnt.items() if c==1]
    nxt=defaultdict(list)
    for a,b in be: nxt[a].append(b)
    bad=[a for a in nxt if len(nxt[a])!=1]
    loops=[]; used=set()
    for a,b in be:
        if (a,b) in used: continue
        loop=[a]; cur=a
        while True:
            n=nxt[cur][0]; used.add((cur,n))
            if n==a: break
            loop.append(n); cur=n
            if len(loop)>100000: break
        loops.append(loop)
    return loops,bad
def seg_intersections(P,loop):
    L=np.array(loop); A=P[L]; B=P[np.roll(L,-1)]; n=len(L); hits=0
    r=B-A
    for i in range(n):
        p=A[i]; ri=r[i]
        den=ri[0]*r[:,1]-ri[1]*r[:,0]; qp=A-p
        with np.errstate(divide='ignore',invalid='ignore'):
            t=(qp[:,0]*r[:,1]-qp[:,1]*r[:,0])/den; u=(qp[:,0]*ri[1]-qp[:,1]*ri[0])/den
        m=(np.abs(den)>1e-15)&(t>1e-9)&(t<1-1e-9)&(u>1e-9)&(u<1-1e-9)
        m[i]=False; m[(i+1)%n]=False; m[(i-1)%n]=False
        hits+=int(m.sum())
    return hits//2
