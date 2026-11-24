import numpy as np, sys
from scipy import ndimage
import scipy.sparse as sp, scipy.sparse.linalg as spl
D=np.load('sceneF.npz'); V=D['head_v'];T=D['head_t']
c=np.array([462.8,-60.0,0.0]); nw=np.array([0,-1.,0]); u=np.array([1.,0,0]); v=np.array([0,0,1.])
G=0.4; U0,U1,V0,V1=-95,95,135,270   # u = x-c, v = z
Ug=np.arange(U0,U1+1e-9,G); Vg=np.arange(V0,V1+1e-9,G); nu,nv=len(Ug),len(Vg)
def uvh(X): X=X-c; return np.stack([X@u,X@v,X@nw],1)
def raster(Vv,Tt,mask=None):
    P=uvh(Vv)[Tt]
    if mask is not None: P=P[mask]
    Hm=np.full((nu,nv),-np.inf)
    e=np.maximum(np.linalg.norm(P[:,1,:2]-P[:,0,:2],axis=1),np.linalg.norm(P[:,2,:2]-P[:,0,:2],axis=1))
    ns=np.clip(np.ceil(e/(G*0.4)).astype(int),1,80)
    for n in np.unique(ns):
        sel=P[ns==n]; a,b=np.meshgrid(np.arange(n+1),np.arange(n+1),indexing='ij'); k=(a+b)<=n; a=a[k]/n; b=b[k]/n
        S=(sel[:,None,0]*(1-a-b)[None,:,None]+sel[:,None,1]*a[None,:,None]+sel[:,None,2]*b[None,:,None]).reshape(-1,3)
        iu=np.round((S[:,0]-U0)/G).astype(int); iv=np.round((S[:,1]-V0)/G).astype(int); ok=(iu>=0)&(iu<nu)&(iv>=0)&(iv<nv)
        np.maximum.at(Hm,(iu[ok],iv[ok]),S[ok,2])
    return Hm
p=V[T]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]; fc=p.mean(1)
seat=((fn[:,2]>0.97)&(fc[:,2]>255))|((fc[:,2]>259.5)&(fn@nw<0.2)&(fc[:,1]>-42))
near=(fc[:,1]<20)
H0=raster(V,T,near&(fn@nw>0.05)&~seat)
Tm=np.isfinite(raster(V,T,near&seat))|~np.isfinite(H0)
UU,VV=np.meshgrid(Ug,Vg,indexing='ij')
dt=lambda m: ndimage.distance_transform_edt(~m)*G
def splat(P):
    m=np.zeros((nu,nv),bool); q=uvh(P); i=np.clip(np.round((q[:,0]-U0)/G).astype(int),0,nu-1); j=np.clip(np.round((q[:,1]-V0)/G).astype(int),0,nv-1); m[i,j]=True
    return ndimage.binary_closing(m,iterations=3)|m
# protected footprint = head verts within 1mm of any part (front-visible ones matter) + part silhouettes for openings
prot=np.zeros((nu,nv),bool)
for k in ['eyeL','domeL','eyeR','domeR','nose','gk12','gk13','earL','earR','armL','armR','hat','tongue']:
    prot|=splat(V[D['dist_'+k]<1.0])
openings=np.zeros((nu,nv),bool)
for k in ['eyeL','eyeR','nose','tongue','gk12','gk13']:
    openings|=ndimage.binary_fill_holes(splat(D[k+'_v']))
dP=dt(prot|openings); dT=dt(Tm)
# slope from H0
Hf=np.where(np.isfinite(H0),H0,np.nan); gy,gx=np.gradient(np.nan_to_num(Hf),G); cosn=1/np.sqrt(1+gx**2+gy**2)
cosn=ndimage.minimum_filter(np.where(np.isfinite(Hf),cosn,0),size=5)
ss=lambda x: np.where(x<=0,0,np.where(x>=1,1,x*x*(3-2*x)))
Wz=ss((cosn-0.30)/0.25)*ss((242-VV)/10)*ss((VV-165)/6)*ss((80-np.abs(UU))/5)
W=ss((dP-0.3)/1.5)*ss((dT-0.3)/2.0)*Wz
W[~np.isfinite(H0)]=0
# crease under nose: per row min of H0 within |u|<5, v 168..214
uc=np.full(nv,np.nan); ci=np.nonzero(np.abs(Ug)<5)[0]
for j in range(nv):
    if 168<=Vg[j]<=214:
        col=np.where(np.isfinite(H0[ci,j]),H0[ci,j],np.inf); uc[j]=Ug[ci[np.argmin(col)]]
uc_s=ndimage.median_filter(np.nan_to_num(uc,nan=0),size=9)
cre=np.where(np.isfinite(uc)[None,:],np.abs(UU-uc_s[None,:]),99)
W*=ss((cre-1.0)/2.0); Wz=Wz*ss((cre-1.0)/2.0)
print('crease u range',np.nanmin(uc),np.nanmax(uc))
lab,nl=ndimage.label(W>0); keep=set()
for (qu,qv) in [(-25,200),(25,200),(-15,232)]:
    keep.add(lab[int(round((qu-U0)/G)),int(round((qv-V0)/G))])
keep.discard(0); W*=np.isin(lab,list(keep)); Wz=Wz*ndimage.binary_dilation(np.isin(lab,list(keep)),iterations=8); print('components',nl,'kept',keep)
U=W>0; X=H0.copy(); bad=~np.isfinite(X); ii=ndimage.distance_transform_edt(bad,return_distances=False,return_indices=True); X=X[ii[0],ii[1]]
idx=-np.ones(U.shape,int); idx[U]=np.arange(U.sum()); N=U.sum(); I,J=np.nonzero(U)
st={}
for a,w1 in [((0,0),-4),((1,0),1),((-1,0),1),((0,1),1),((0,-1),1)]:
    for b_,w2 in [((0,0),-4),((1,0),1),((-1,0),1),((0,1),1),((0,-1),1)]:
        k=(a[0]+b_[0],a[1]+b_[1]); st[k]=st.get(k,0)+w1*w2
rows=[];cols=[];vals=[];b=np.zeros(N)
for (di,dj),w in st.items():
    i2=np.clip(I+di,0,nu-1); j2=np.clip(J+dj,0,nv-1); t=idx[i2,j2]; r=idx[I,J]; k=t>=0
    rows.append(r[k]); cols.append(t[k]); vals.append(np.full(k.sum(),float(w))); np.subtract.at(b,r[~k],w*X[i2[~k],j2[~k]])
A=sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(N,N))/G**4
LAM=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
Hs=X.copy(); Hs[U]=spl.spsolve((A+LAM*sp.identity(N)).tocsc(),b/G**4+LAM*X[U])
Dd=np.where(U,Hs-X,0)
print('LAM',LAM,'unknowns',N,'disp max %.3f min %.3f'%(Dd.max(),Dd.min()),'W*disp max %.3f min %.3f'%((W*Dd).max(),(W*Dd).min()))
np.savez('field_f.npz',Wz=Wz,Hs=Hs,H0=np.where(np.isfinite(H0),H0,np.nan),W=W,dP=dP,dT=dT,G=G,U0=U0,V0=V0,nu=nu,nv=nv,c=c,nw=nw,u=u,v=v)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(24,8)); ext=[U0,U1,V0,V1]
im=ax[0].imshow((W*Dd).T,origin='lower',extent=ext,cmap='RdBu',vmin=-.6,vmax=.6); plt.colorbar(im,ax=ax[0]); ax[0].set_title('applied disp')
for a_,HH,t in [(ax[1],X,'lap before'),(ax[2],X+W*Dd,'lap after')]:
    L=ndimage.laplace(HH)/G**2; L[~np.isfinite(H0)]=np.nan; a_.imshow(np.clip(ndimage.gaussian_filter(np.nan_to_num(L),0.7),-.5,.5).T,origin='lower',extent=ext,cmap='RdBu'); a_.set_title(t)
for a_ in ax:
    a_.contour(Ug,Vg,W.T,[0.01,0.5],colors=['g','k'],linewidths=.8); a_.contour(Ug,Vg,(prot|openings).T.astype(float),[0.5],colors='orange',linewidths=.6)
    a_.set_xlim(-90,90); a_.set_ylim(140,268)
plt.tight_layout(); plt.savefig('mapF.png',dpi=55)
