import numpy as np, sys
from scipy import ndimage
import scipy.sparse as sp, scipy.sparse.linalg as spl
D=np.load('sceneU.npz'); V=D['head_v'];T=D['head_t']
_p=D['head_v'][D['head_t']]; _fn=np.cross(_p[:,1]-_p[:,0],_p[:,2]-_p[:,0]); _a=np.linalg.norm(_fn,axis=1); _fn/=np.maximum(_a,1e-12)[:,None]; _fc=_p.mean(1)
_m=(_fc[:,0]>415)&(_fc[:,0]<510)&(_fc[:,2]>228)&(_fc[:,2]<263)&(_fc[:,1]<-35)&(_fn[:,1]<-0.3)
nw=np.average(_fn[_m],axis=0,weights=_a[_m]); nw[0]=0; nw/=np.linalg.norm(nw)
c=np.array([462.8,-55.0,245.0]); u=np.cross([0,0,1.],nw); u/=np.linalg.norm(u); v=np.cross(nw,u); print('frame nw',nw.round(3),'u',u.round(3),'v',v.round(3))
G=0.3; U0,U1,V0,V1=-75,75,-40,32   # u = x-c, v = z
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
    prot|=splat(V[D['dist_'+k]<(0.2 if k in ('eyeL','domeL','eyeR','domeR') else 1.0)])
openings=np.zeros((nu,nv),bool)
for k in ['eyeL','eyeR','nose','tongue','gk12','gk13']:
    openings|=ndimage.binary_fill_holes(splat(D[k+'_v']))
dP=dt(prot|openings); dT=dt(Tm)
# slope from H0
Hf=np.where(np.isfinite(H0),H0,np.nan); gy,gx=np.gradient(np.nan_to_num(Hf),G); cosn=1/np.sqrt(1+gx**2+gy**2)
cosn=ndimage.minimum_filter(np.where(np.isfinite(Hf),cosn,0),size=5)
ss=lambda x: np.where(x<=0,0,np.where(x>=1,1,x*x*(3-2*x)))
Zc=c[2]+UU*u[2]+VV*v[2]+np.nan_to_num(H0,nan=0,neginf=0)*nw[2]
Wz=ss((cosn-0.30)/0.25)*ss((Zc-222)/8)*ss((70-np.abs(UU))/4)
W=ss((dP-0.3)/1.5)*ss((dT-0.3)/2.0)*Wz
W[~np.isfinite(H0)]=0
lab,nl=ndimage.label(W>0); keep=set()
_sz=ndimage.sum(np.ones_like(lab),lab,index=np.arange(1,nl+1)); keep=set((np.nonzero(_sz>10000)[0]+1).tolist()); print('comp sizes',sorted(_sz.astype(int))[-8:])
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
np.savez('field_u.npz',Wz=Wz,Hs=Hs,H0=np.where(np.isfinite(H0),H0,np.nan),W=W,dP=dP,dT=dT,G=G,U0=U0,V0=V0,nu=nu,nv=nv,c=c,nw=nw,u=u,v=v)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(24,8)); ext=[U0,U1,V0,V1]
im=ax[0].imshow((W*Dd).T,origin='lower',extent=ext,cmap='RdBu',vmin=-.6,vmax=.6); plt.colorbar(im,ax=ax[0]); ax[0].set_title('applied disp')
for a_,HH,t in [(ax[1],X,'lap before'),(ax[2],X+W*Dd,'lap after')]:
    L=ndimage.laplace(HH)/G**2; L[~np.isfinite(H0)]=np.nan; a_.imshow(np.clip(ndimage.gaussian_filter(np.nan_to_num(L),0.7),-.5,.5).T,origin='lower',extent=ext,cmap='RdBu'); a_.set_title(t)
for a_ in ax:
    a_.contour(Ug,Vg,W.T,[0.01,0.5],colors=['g','k'],linewidths=.8); a_.contour(Ug,Vg,(prot|openings).T.astype(float),[0.5],colors='orange',linewidths=.6)
    a_.set_xlim(-75,75); a_.set_ylim(-40,32)
plt.tight_layout(); plt.savefig('mapU.png',dpi=55)
