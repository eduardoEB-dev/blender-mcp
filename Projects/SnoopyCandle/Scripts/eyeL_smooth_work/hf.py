import numpy as np
from scipy import ndimage
D=np.load('scene.npz')
c=np.array([446.67,-53.4,245.15]); nw=np.array([-0.371,-0.863,0.344]); nw/=np.linalg.norm(nw)
u=np.cross([0,0,1.],nw); u/=np.linalg.norm(u); v=np.cross(nw,u)
G=0.25; U0,U1,V0,V1=-56,30,-52,30
Ug=np.arange(U0,U1+1e-9,G); Vg=np.arange(V0,V1+1e-9,G)
def uvh(X): X=X-c; return np.stack([X@u,X@v,X@nw],1)
def raster(Vv,T,mode='max',facemask=None):
    P=uvh(Vv)[T]
    if facemask is not None: P=P[facemask]
    Hm=np.full((len(Ug),len(Vg)),-np.inf if mode=='max' else 0.)
    e=np.maximum(np.linalg.norm(P[:,1,:2]-P[:,0,:2],axis=1),np.linalg.norm(P[:,2,:2]-P[:,0,:2],axis=1))
    ns=np.clip(np.ceil(e/(G*0.4)).astype(int),1,60)
    for n in np.unique(ns):
        sel=P[ns==n]
        a,b=np.meshgrid(np.arange(n+1),np.arange(n+1),indexing='ij'); k=(a+b)<=n; a=a[k]/n; b=b[k]/n
        S=sel[:,None,0]*(1-a-b)[None,:,None]+sel[:,None,1]*a[None,:,None]+sel[:,None,2]*b[None,:,None]
        S=S.reshape(-1,3); iu=np.round((S[:,0]-U0)/G).astype(int); iv=np.round((S[:,1]-V0)/G).astype(int)
        ok=(iu>=0)&(iu<len(Ug))&(iv>=0)&(iv<len(Vg))
        np.maximum.at(Hm,(iu[ok],iv[ok]),S[ok,2])
    return Hm
if __name__=='__main__':
    V=D['head_v'];T=D['head_t']
    p=V[T]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]
    fc=p.mean(1)-c; near=(np.abs(fc@u)<45)&(np.abs(fc@v)<45)&(np.abs(fc@nw)<40)
    Hh=raster(V,T,'max',near&(fn@nw>0.05))
    masks={k:np.isfinite(raster(D[k+'_v'],D[k+'_t'])) for k in ['eyeL','eyeR','nose','gk12','gk13']}
    np.savez('hf.npz',Hh=Hh,**masks)
    print('done',np.isfinite(Hh).mean())
