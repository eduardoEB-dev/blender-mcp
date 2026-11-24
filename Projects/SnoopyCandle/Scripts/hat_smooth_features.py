# Hat smooth on 0.4 mm voxel remesh, weighted implicit Laplacian: T everywhere, T*FEAT in user feature zones
# (top piping z>=ZTOP all round; front band z ZB0..ZB1, ang A0..A1), 0 near exact faces (recess, brim, cuff, head) w/ RAMP.
# Recess NOT pinned (recut exact; pinning left voxel steps on rim). Volume restored along normals. Exact faces recut afterwards in Blender (hat_smooth_features_cut.py).
# py hat_smooth_features.py <dir> out.npz T FEAT RAMP
import sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
D,out=sys.argv[1],sys.argv[2]; T=float(sys.argv[3]); FEAT=float(sys.argv[4]); RAMP=float(sys.argv[5])
ZTOP=311.0; ZB0,ZB1=272.0,293.0; A0,A1=-125.0,-15.0; TR=2.0; TA=5.0
cx,cy,RR,ZF=234.3045,2.6945,53.0,280.5
h=np.load(D+'/hat_remesh.npz'); v,t=h['V'],h['F']; n=len(v)
def surf(X): return np.r_[X['V'],X['V'][X['F']].mean(1)]
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
r=np.hypot(v[:,0]-cx,v[:,1]-cy); a=np.degrees(np.arctan2(v[:,1]-cy,v[:,0]-cx)); z=v[:,2]
ftop=ss((z-(ZTOP-TR))/TR)
fband=ss((z-(ZB0-TR))/TR)*ss(((ZB1+TR)-z)/TR)*ss((a-(A0-TA))/TA)*ss(((A1+TA)-a)/TA)
f=np.maximum(ftop,fband)                    # 1 inside feature zone
w=(1-f)+f*FEAT
drec=np.where(z>=ZF,np.abs(r-RR),99.0); drec=np.minimum(drec,np.where(r<=RR,np.abs(z-ZF),99.0))
dmin=np.minimum.reduce([cKDTree(surf(np.load(D+'/nb__SC_Piece.npz'))).query(v)[0],
    cKDTree(surf(np.load(D+'/cres5_cuff.npz'))).query(v)[0],cKDTree(surf(np.load(D+'/nb_PlushDog.npz'))).query(v)[0]])
pin=dmin<0.3; w*=ss((dmin-0.3)/RAMP); w[pin]=0
print('verts',n,'feature',(f>0.5).sum(),'pinned',pin.sum())
e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=np.unique(np.sort(e,1),axis=0)
A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
deg=np.asarray(A.sum(1)).ravel(); L=sp.diags(deg)-A
# (I + T W D^-1 L) X = X0  -> symmetric form: (D/W' + T L) with W'=w (pinned rows -> identity)
w[w<1e-3]=0; free=w>0; Wd=np.where(free,w,1.0)
Sm=(sp.diags(np.where(free,deg/Wd,1.0))+T*sp.diags(free.astype(float))@L@sp.diags(free.astype(float))).tocsr()
X=v.copy()
for k in range(3):
    rhs=np.where(free,deg/Wd*v[:,k],v[:,k]) + T*(-(sp.diags(free.astype(float))@L@sp.diags((~free).astype(float)))@v[:,k])
    sol,info=sl.cg(Sm,rhs,x0=v[:,k],rtol=0,atol=1e-3,maxiter=5000); X[:,k]=np.where(free,sol,v[:,k]); print('cg',k,info)
def vol(x): p,q,s=x[t[:,0]],x[t[:,1]],x[t[:,2]]; return np.einsum('ij,ij->i',p,np.cross(q,s)).sum()/6
def vnorm(x):
    fn=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]); nn=np.zeros_like(x)
    for k in range(3): np.add.at(nn,t[:,k],fn)
    l=np.linalg.norm(nn,axis=1); return nn/np.maximum(l,1e-12)[:,None], l/6
V0=vol(v); V1=vol(X); wv=np.minimum(w/max(w.max(),1e-9),1)
for _ in range(3):
    nn,ar=vnorm(X); hh=(V0-vol(X))/(ar*wv).sum(); X=X+nn*(hh*wv)[:,None]
dev=np.linalg.norm(X-v,axis=1)
print(f'T {T} feat {FEAT} vol {V0:.0f}->{V1:.0f}->{vol(X):.0f} dev p50 {np.median(dev):.3f} p95 {np.percentile(dev,95):.3f} max {dev.max():.3f}; feature-zone dev p95 {np.percentile(dev[f>0.9],95):.3f}; pinned max {dev[pin].max():.1e}')
np.savez(out,V=X,F=t)
