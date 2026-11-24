import numpy as np, json, scipy.sparse as sp, scipy.sparse.linalg as spl
from matplotlib.path import Path
from scipy import ndimage as nd
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load('grid.npy'); g=A[0]; N=len(g); h=0.25
H=np.load('Hmulti.npy'); HO=H[...,0]; Z=np.load('Zvis.npy'); HH=np.load('HH.npy'); cov=HO-HH
nh=(~np.isnan(H)).sum(2)
def tof(P): q=P-c; return np.c_[q@a,q@b,q@n]
FR=tof(np.array(json.load(open('picks.json')))+[85,0,0]); BK=tof(np.array(json.load(open('back.json')))+[85,0,0])
BK=BK[np.argsort(BK[:,1])]                         # bottom -> top
redh=FR[FR[:,1]>7.5]; redh=redh[np.argsort(-redh[:,1])]  # top hidden red, top -> down
# --- polygon: blue bottom->top, red hidden top->down, Z right edge top->bottom, Z bottom, back to blue
rows=[i for i in range(N) if Z[i].any()]
right=[(g[np.where(Z[i])[0].max()]+1.0,g[i]) for i in rows][::-1]  # top->bottom, +1 margin
ib=rows[0]; zb=g[ib]
bottom=[(g[np.where(Z[ib])[0].max()]+1.0,zb-1.0),(g[np.where(Z[ib])[0].min()],zb-1.0)]
poly=np.array([p[:2] for p in BK]+[p[:2] for p in redh]+right+bottom)
# smooth polygon (closed) a bit, resample 0.3
def resample(P,ds):
    P=np.r_[P,P[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    t=np.arange(0,L[-1],ds); return np.c_[np.interp(t,L,P[:,0]),np.interp(t,L,P[:,1])]
poly=resample(poly,0.2)
for _ in range(30): poly=0.25*np.roll(poly,1,0)+0.5*poly+0.25*np.roll(poly,-1,0)
poly=resample(poly,0.3)
np.save('poly.npy',poly)
Om=Path(poly).contains_points(np.c_[A.ravel(),B.ravel()]).reshape(A.shape)
print('Omega cells',Om.sum())
# --- biharmonic solver on grid
idx=np.arange(N*N).reshape(N,N)
def lap():
    I=[];J=[];V=[]
    for (di,dj) in [(0,1),(0,-1),(1,0),(-1,0)]:
        i0=idx[max(0,-di):N-max(0,di), max(0,-dj):N-max(0,dj)].ravel(); i1=idx[max(0,di):N-max(0,-di) if max(0,-di)>0 else N, max(0,dj):N-max(0,-dj) if max(0,-dj)>0 else N].ravel()
        I+=list(i0); J+=list(i1); V+=[1.0]*len(i0)
    W=sp.coo_matrix((V,(I,J)),shape=(N*N,N*N)).tocsr(); return sp.diags(np.asarray(W.sum(1)).ravel())-W
L=lap(); Bi=(L@L).tocsr()
def solve(cons_idx,cons_val,M=None):
    M=Bi if M is None else M
    x=np.zeros(N*N); fixed=np.zeros(N*N,bool); fixed[cons_idx]=True; x[cons_idx]=cons_val
    fr_=~fixed; Aff=M[fr_][:,fr_]; rhs=-M[fr_][:,fixed]@x[fixed]
    x[fr_]=spl.spsolve(Aff.tocsc(),rhs); return x.reshape(N,N)
def cell(p): return idx[int(round((p[1]-g[0])/h)), int(round((p[0]-g[0])/h))]
# R constraints
gapR0=Z&(nh>=3)&((H[...,1]-H[...,2])>0.08)&(H[...,2]>-16)&((H[...,0]-H[...,1])<24)
gapR=gapR0
# bottom crease (lobe underside meets jaw), rows b in [-19,-9.5]: first Z cell from back with valid underside
under=Z&(nh>=2)&(H[...,1]>-16)&((H[...,0]-H[...,1])<24)
crease=[]
for i in range(N):
    if not (-19.5<=g[i]<=-9.0): continue
    js=np.where(under[i]&gapR0[i])[0]
    if len(js)==0: continue
    j=js.min(); crease.append((i,j,H[i,j,1]))
crease=np.array(crease)
ok=np.ones(len(crease),bool)
bb_=g[crease[:,0].astype(int)]; aa_=g[crease[:,1].astype(int)]
for it in range(3):
    p=np.polyfit(bb_[ok],aa_[ok],3); ok=np.abs(aa_-np.polyval(p,bb_))<0.9
crease=crease[ok]; np.save('crease_bot.npy',crease)
near=np.zeros_like(gapR)
for i,j,_ in crease: near[int(i),int(j):int(j)+5]=True
gapR2=gapR&~near
gm=np.where(gapR2,(H[...,1]+H[...,2])/2,0.0); w_=gapR2.astype(float)
gms=nd.gaussian_filter(gm,2)/np.maximum(nd.gaussian_filter(w_,2),1e-6)
ci=list(idx[gapR2]); cv=list(gms[gapR2])
for i,j,hv in crease: ci.append(idx[int(i),int(j)]); cv.append(hv-0.05)
shoulder=Om&~Z&(B<-17.5)&(A>2.5)&(cov<0.2)&(HO<3.5)&(HO>-3)
sh=(cov<0.2)&(B>-21.5)&(B<-19)&(A>9)&(A<14)&(HO<3.5)&(HO>-3)
cf=np.linalg.lstsq(np.c_[A[sh],B[sh],np.ones(sh.sum())],HO[sh],rcond=None)[0]; print('shoulder plane',cf.round(3))
seat=Om&(B<-19.5)&(A>4)
HS=HO.copy(); HS[seat]=(np.c_[A[seat],B[seat],np.ones(seat.sum())]@cf); shoulder=shoulder|seat
np.save('shoulder.npy',shoulder); print('shoulder seat cells',shoulder.sum())
ci+=list(idx[shoulder]); cv+=list(HS[shoulder]+0.4)
for p in FR[FR[:,1]>7.5]: ci.append(cell(p)); cv.append(p[2])
for p in BK: ci.append(cell(p)); cv.append(p[2])
ci=np.array(ci); cv=np.array(cv); u,k=np.unique(ci,return_index=True)
R=solve(u,cv[k],L.tocsr())
# T constraints: visible lobe skin, pocket mid, blue
gapT=H[...,1]-H[...,2]
pocket0=(~Z)&Om&(cov>0.2)&(nh>=3)&(gapT>0.15)&(A>-4)&(H[...,2]>-6)&(np.abs(H[...,2]-HH)<0.3)
lab,nl=nd.label(pocket0); sz=nd.sum(pocket0,lab,range(1,nl+1)); pocket=np.isin(lab,1+np.where(sz>=30)[0])
ti=list(idx[Z])+list(idx[pocket]); tv=list(HO[Z])+list((H[...,2]+np.minimum(0.5*gapT,1.0))[pocket])
for p in BK: ti.append(cell(p)); tv.append(p[2])
ti=np.array(ti); tv=np.array(tv); u,k=np.unique(ti,return_index=True)
T=solve(u,tv[k])
np.savez('fields.npz',R=R,T=T,Om=Om,pocket=pocket,gapR=gapR,Tp=np.where(pocket,H[...,2]+np.minimum(0.5*gapT,1.0),np.nan))
print('pocket cells',pocket.sum(),'gapR',gapR.sum())
th=T-R; print('thickness in Omega: min %.2f p5 %.2f max %.2f'%(th[Om].min(),np.percentile(th[Om],5),th[Om].max()))
