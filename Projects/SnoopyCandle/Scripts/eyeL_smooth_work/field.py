from hf import *
from scipy.spatial import ConvexHull
from matplotlib.path import Path
import scipy.sparse as sp, scipy.sparse.linalg as spl
V=D['head_v'];T=D['head_t']
p=V[T]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]
fc=p.mean(1)-c; near=(np.abs(fc@u)<48)&(np.abs(fc@v)<48)&(np.abs(fc@nw)<40)
top=((fn[:,2]>0.97)&(p[:,:,2].mean(1)>255))|((p[:,:,2].mean(1)>259.5)&(fn@nw<0.2))
H0=raster(V,T,'max',near&(fn@nw>0.05)&~top)
Tm=np.isfinite(raster(V,T,'max',near&top))|~np.isfinite(H0)
UU,VV=np.meshgrid(Ug,Vg,indexing='ij'); Q=np.c_[UU.ravel(),VV.ravel()]
def hull(k):
    P=uvh(D[k+'_v'])[:,:2]; hv=P[ConvexHull(P).vertices]; return Path(hv).contains_points(Q).reshape(UU.shape)
mL=hull('eyeL'); mR=hull('eyeR'); mN=hull('nose')|hull('gk12')|hull('gk13')
dt=lambda m: ndimage.distance_transform_edt(~m)*G
dE,dR,dN,dT=dt(mL),dt(mR),dt(mN),dt(Tm)
EU=np.load('ear_uv.npy'); Em=np.zeros(UU.shape,bool)
_i=np.clip(np.round((EU[:,0]-U0)/G).astype(int),0,len(Ug)-1); _j=np.clip(np.round((EU[:,1]-V0)/G).astype(int),0,len(Vg)-1); Em[_i,_j]=True
Em=ndimage.binary_closing(Em,iterations=4)
# everything behind the ear front edge (smaller u) in rows that have ear contact
_front=np.full(len(Vg),-1e9)
for j in range(len(Vg)):
    k=np.nonzero(Em[:,max(0,j-2):j+3].any(1))[0]
    if len(k): _front[j]=Ug[k.max()]
Eb=Em|(UU<=_front[None,:])
dEar=dt(Eb); np.save('Eb.npy',Eb)
R0,R1=16.0,32.0
Wout=lambda dE,dR,dN,uu,vv,dEa: ss((R1-dE)/(R1-R0))*ss((dR-1.5)/2.0)*ss((dN-2.0)/3.0)*ss((12.5-uu)/3.5)*ss((uu+40)/3)*ss((vv+50)/2.5)*ss((dEa-0.3)/1.5)
Wfun=lambda dE,dR,dN,dT,uu,vv,dEa: ss((dE-0.8)/2.0)*ss((dT-0.3)/2.0)*Wout(dE,dR,dN,uu,vv,dEa)
ss=lambda x: np.where(x<=0,0,np.where(x>=1,1,x*x*(3-2*x)))
RIM,RR=PARAMS=(1.0,2.0)
W=Wfun(dE,dR,dN,dT,UU,VV,dEar)
W[mL]=0
# biharmonic fill where W>0
U=W>0; idx=-np.ones(U.shape,int); idx[U]=np.arange(U.sum()); N=U.sum()
X=H0.copy(); _bad=~np.isfinite(X); _i=ndimage.distance_transform_edt(_bad,return_distances=False,return_indices=True); X=X[_i[0],_i[1]]
print('filled knowns near region',(_bad&ndimage.binary_dilation(U,iterations=2)).sum())
rows=[];cols=[];vals=[];b=np.zeros(N)
st={}
for (a,w1) in [((0,0),-4),((1,0),1),((-1,0),1),((0,1),1),((0,-1),1)]:
    for (bq,w2) in [((0,0),-4),((1,0),1),((-1,0),1),((0,1),1),((0,-1),1)]:
        k=(a[0]+bq[0],a[1]+bq[1]); st[k]=st.get(k,0)+w1*w2
I,J=np.nonzero(U)
for (di,dj),w in st.items():
    ii,jj=I+di,J+dj; t=idx[ii,jj]; r=idx[I,J]
    k=t>=0; rows+=list(r[k]); cols+=list(t[k]); vals+=[w]*k.sum()
    np.subtract.at(b,r[~k],w*X[ii[~k],jj[~k]])
A=sp.csr_matrix((vals,(rows,cols)),shape=(N,N))/G**4
import sys; LAM=float(sys.argv[1]) if len(sys.argv)>1 else 6.0
Hs=X.copy(); Hs[U]=spl.spsolve((A+LAM*sp.identity(N)).tocsc(),b/G**4+LAM*X[U])
Dd=np.where(U,Hs-H0,0)
Dd=np.where(U,Hs-H0,0); print('LAM',LAM,'rms disp %.3f'%np.sqrt((Dd[U]**2).mean()),'unknowns',N,'disp max %.3f min %.3f'%(Dd.max(),Dd.min()),'W*disp max %.3f min %.3f'%((W*Dd).max(),(W*Dd).min()))
np.savez('field_s.npz',dEar=dEar,Hs=Hs,H0=H0,W=W,dE=dE,dR=dR,dN=dN,dT=dT,G=G,U0=U0,V0=V0,nu=len(Ug),nv=len(Vg),c=c,nw=nw,u=u,v=v)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(21,7)); ext=[U0,U1,V0,V1]
im=ax[0].imshow(np.where(U,W*Dd,np.nan).T,origin='lower',extent=ext,cmap='RdBu',vmin=-.6,vmax=.6); plt.colorbar(im,ax=ax[0]); ax[0].set_title('applied disp W*(Hs-H0)')
Hn=H0+W*np.where(U,Hs-H0,0)
for a_,HH,tt in [(ax[1],H0,'lap before'),(ax[2],Hn,'lap after')]:
    L=ndimage.laplace(np.nan_to_num(HH))/G**2; L[Tm]=np.nan
    a_.imshow(np.clip(L,-.6,.6).T,origin='lower',extent=ext,cmap='RdBu'); a_.set_title(tt)
for a_ in ax:
    a_.contour(Ug,Vg,W.T,[0.01,0.5,0.999],colors=['g','g','k'],linewidths=.8)
    for m,col in [(mL,'r'),(mR,'m'),(mN,'k')]: a_.contour(Ug,Vg,m.T.astype(float),[0.5],colors=col)
    a_.set_xlim(-56,25); a_.set_ylim(-52,28)
plt.tight_layout(); a_=ax[0]; a_.contour(Ug,Vg,Eb.T.astype(float),[0.5],colors='orange')
plt.savefig('map3_%g.png'%LAM,dpi=60)
