"""tongue hollow + nose ring (venv). Head skin above the tongue (dent + stepped ledge) rebuilt as thin plate, skin round the nose long-wave faired; only points move, contact faces + crease line stay.
cwd = work folder with fd_*.npz (n0_dump.py). args: nose fairing wavelength mm, z where the crease ends above the tongue"""
import sys,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl; sys.path.insert(0,sys.path[0]+"/../toe_hand_resurface"); from fair import ops,lap
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
CN,ZC=map(float,sys.argv[1:3]); ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); h=np.load("fd_V5_Head.npz"); c,t=h["c"].copy(),h["t"]; c0=c.copy()
def surf(n):
    q=np.load("fd_"+n+".npz"); v=q["c"][q["t"]]; return cKDTree(np.concatenate([q["c"],v.mean(1)]))
tongue,nose=surf("V5_PlushTongue"),surf("_TMP_V5_PlushNose_BackSmooth")
# crease line: deepest point per z
zz=np.arange(ZC-1,214,.25); s=c[(abs(c[:,0]-463)<2.2)&(c[:,1]<-55)&(c[:,2]>ZC-2)&(c[:,2]<215)]; xl=[]
for z in zz:
    k=s[abs(s[:,2]-z)<.25]; b=np.round(k[:,0]/.2); f={q:k[b==q,1].min() for q in np.unique(b)}; xl.append(.2*max(f,key=f.get))
xl=gaussian_filter1d(np.array(xl),6,mode="nearest"); XC=lambda z:np.interp(z,zz,xl); print("crease x",XC([ZC,190,200,212]).round(2))
def go(name,reg,wf,cut,crease=True,skip=None):
    T=t[reg[t].all(1)&(True if skip is None else ~skip)]; u,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3); P=c[u]; A,m,N=ops(P,T); w=wf(P,N); A=A.tocoo(); a,b=P[A.row],P[A.col]; zm=(a+b)[:,2]/2
    on=np.where(((a[:,0]-XC(a[:,2]))*(b[:,0]-XC(b[:,2]))<=0)&(zm>ZC)&(zm<213.5),1e-3 if crease else 1.,1.); Lc=lap(sp.coo_matrix((A.data*on,(A.row,A.col)),A.shape).tocsr())
    if crease: w[(abs(P[:,0]-XC(P[:,2]))<.22)&(P[:,2]>ZC)&(P[:,2]<213.5)]=0
    e=np.sort(np.concatenate([T[:,:2],T[:,1:],T[:,[2,0]]]),1); q,k=np.unique(e,axis=0,return_counts=True); bd=np.zeros(len(P),bool); bd[q[k==1].ravel()]=True; w[bd]=0
    f=np.where(w>0)[0]; x=np.where(w<=0)[0]; lam=(cut/(2*np.pi))**4; dw=np.minimum(m*(1-w)/np.maximum(w,1e-6),1e6); K=(lam*Lc.T@sp.diags(~bd/m)@Lc+sp.diags(dw)).tocsr()
    X=P.copy(); X[f]=sl.spsolve(K[f][:,f].tocsc(),dw[f][:,None]*P[f]-K[f][:,x]@P[x]); mv=np.linalg.norm(X-P,axis=1); c[u]=X; print(name,"points",len(f),"move p50/95/max",np.percentile(mv[f],[50,95,100]).round(2),"in/out",((X-P)*N).sum(1).min().round(2),((X-P)*N).sum(1).max().round(2))
def wt(P,N):
    d=tongue.query(P)[0]; r=np.hypot((P[:,0]-463)/15.,(P[:,2]-185.5)/7.5); w=1-ss((r-.75)/.35); w=np.minimum(w,ss((d-.15)/1.2)); w[N[:,1]>.35]=0; return w
go("tongue",(abs(c[:,0]-463)<24)&(c[:,1]<-44)&(c[:,2]>172)&(c[:,2]<200),wt,14.)
def wj(P,N):   # last mm of the crease de-jagged
    w=.5*(1-ss((abs(P[:,0]-463)-2)/2))*(1-ss((abs(P[:,2]-188)-3.5)/2.5)); w=np.minimum(w,ss((tongue.query(P)[0]-.15)/.8)); w[N[:,1]>.5]=0; return w
for _ in range(2): go("crease end",(abs(c[:,0]-463)<7)&(c[:,1]<-44)&(c[:,2]>178)&(c[:,2]<197),wj,4.,False)
m=c[t].mean(1); k=np.where((abs(m[:,0]-462.8)<34)&(m[:,1]<-52)&(abs(m[:,2]-223.3)<27))[0]; el=np.hypot((m[k][:,0]-462.8)/12.6,(m[k][:,2]-223.3)/8.2)
pk=k[(el<1.02)|(nose.query(m[k])[0]<.22)]; ispk=np.zeros(len(t),bool); ispk[pk]=True; tk=np.zeros(len(c),bool); tk[t[ispk].ravel()]=True; pin=tk   # pocket faces incl. its edge: never move
def wn(P,N): w=.5*(1-ss((nose.query(P)[0]-6)/5)); w[cKDTree(c[pin]).query(P)[0]<1e-6]=0; return w
go("nose",(abs(c[:,0]-462.8)<34)&(c[:,1]<-52)&(abs(c[:,2]-223.3)<27),wn,CN,skip=ispk)
np.savez("head_new.npz",c=c)
