# Hat smooth in place (same topology) keeping user features: top piping zone (z>=ZTOP, all round) + front band (z ZB0..ZB1, ang A0..A1),
# + exact faces: candle recess, brim seat, cuff seat, head glue face. Implicit Laplacian w/ smoothstep ramp from pins, volume restore.
# py hat_smooth_keep.py <dir with nb__SC_Rest.npz nb__SC_Piece.npz nb_PlushDog.npz cres5_cuff.npz> out.npz T RAMP
import sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
D,out=sys.argv[1],sys.argv[2]; T=float(sys.argv[3]); RAMP=float(sys.argv[4])
ZTOP=311.0; ZB0,ZB1=272.0,293.0; A0,A1=-125.0,-15.0
cx,cy,RR,ZF=234.3045,2.6945,53.0,280.5
h=np.load(D+'/nb__SC_Rest.npz'); v,t=h['V'],h['F']; n=len(v)
def surf(X): return np.r_[X['V'],X['V'][X['F']].mean(1)]
r=np.hypot(v[:,0]-cx,v[:,1]-cy); a=np.degrees(np.arctan2(v[:,1]-cy,v[:,0]-cx))
top=v[:,2]>=ZTOP
band=(v[:,2]>=ZB0)&(v[:,2]<=ZB1)&(a>=A0)&(a<=A1)
recess=((np.abs(r-RR)<0.05)&(v[:,2]>=ZF-0.05))|((np.abs(v[:,2]-ZF)<0.05)&(r<=RR+0.05))
dbr=cKDTree(surf(np.load(D+'/nb__SC_Piece.npz'))).query(v)[0]
dcf=cKDTree(surf(np.load(D+'/cres5_cuff.npz'))).query(v)[0]
ddg=cKDTree(surf(np.load(D+'/nb_PlushDog.npz'))).query(v)[0]
pin=top|band|recess|(dbr<0.1)|(dcf<0.05)|(ddg<0.3)
print('pins: top',top.sum(),'band',band.sum(),'recess',recess.sum(),'brim',(dbr<0.1).sum(),'cuff',(dcf<0.05).sum(),'head',(ddg<0.3).sum(),'total',pin.sum(),'of',n)
dp,_=cKDTree(v[pin]).query(v); u=np.clip(dp/RAMP,0,1); w=u*u*(3-2*u); w[pin]=0
e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=np.unique(np.sort(e,1),axis=0)
A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
deg=np.asarray(A.sum(1)).ravel(); L=sp.eye(n)-sp.diags(1/deg)@A
lu=sl.splu((sp.eye(n)+sp.diags(T*w)@L).tocsc())
X=np.column_stack([lu.solve(v[:,k]) for k in range(3)])
def vol(x): p,q,s=x[t[:,0]],x[t[:,1]],x[t[:,2]]; return np.einsum('ij,ij->i',p,np.cross(q,s)).sum()/6
def vnorm(x):
    fn=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]); nn=np.zeros_like(x)
    for k in range(3): np.add.at(nn,t[:,k],fn)
    l=np.linalg.norm(nn,axis=1); return nn/np.maximum(l,1e-12)[:,None], l/6
V0=vol(v); V1=vol(X)
for _ in range(3):
    nn,ar=vnorm(X); h_=(vol(v)-vol(X))/(ar*w).sum(); X=X+nn*(h_*w)[:,None]
dev=np.linalg.norm(X-v,axis=1); m=w>0
print(f'T {T} ramp {RAMP} moving {m.sum()} vol {V0:.0f} -> {V1:.0f} -> {vol(X):.0f}; dev p50 {np.median(dev[m]):.3f} p95 {np.percentile(dev[m],95):.3f} max {dev.max():.3f}; pinned max {dev[~m].max():.1e}')
np.savez(out,v=X,t=t,pin=pin)
