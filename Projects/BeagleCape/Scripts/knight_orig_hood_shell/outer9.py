import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage
lo=np.array([145.,-35.,82.]); hi=np.array([250.,55.,163.]); h=0.3
n=np.ceil((hi-lo)/h).astype(int)
def voxel(V,F):
    T=V[F]; keep=(T.max(1)[:,:2]>lo[:2]).all(1)&(T.min(1)[:,:2]<hi[:2]).all(1); T=T[keep]
    x0=T[:,:,0].min(1); x1=T[:,:,0].max(1); y0=T[:,:,1].min(1); y1=T[:,:,1].max(1)
    i0=np.ceil((x0-lo[0])/h-.5).astype(int); i1=np.floor((x1-lo[0])/h-.5).astype(int)
    j0=np.ceil((y0-lo[1])/h-.5).astype(int); j1=np.floor((y1-lo[1])/h-.5).astype(int)
    ni=np.maximum(i1-i0+1,0); nj=np.maximum(j1-j0+1,0); hits=[]
    for di in range(ni.max()):
      for dj in range(nj.max()):
        m=(di<ni)&(dj<nj); I=i0[m]+di; J=j0[m]+dj; t=T[m]
        px=lo[0]+(I+.5)*h+1.234e-4; py=lo[1]+(J+.5)*h+2.718e-4
        a,b,c=t[:,0],t[:,1],t[:,2]
        v0=b[:,:2]-a[:,:2]; v1=c[:,:2]-a[:,:2]; v2=np.stack([px,py],1)-a[:,:2]
        den=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; ok=np.abs(den)>1e-14
        u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/np.where(ok,den,1); w=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/np.where(ok,den,1)
        ins=ok&(u>=0)&(w>=0)&(u+w<=1); z=a[:,2]+u*(b[:,2]-a[:,2])+w*(c[:,2]-a[:,2])
        hits.append(np.stack([I[ins],J[ins],z[ins]],1))
    H=np.concatenate(hits); inside=np.zeros(n,bool)
    key=(H[:,0]*n[1]+H[:,1]).astype(np.int64); o=np.lexsort((H[:,2],key)); H=H[o]; key=key[o]
    st=np.r_[0,np.where(np.diff(key))[0]+1,len(key)]
    for s,e in zip(st[:-1],st[1:]):
        zz=H[s:e,2]
        if len(zz)%2: continue
        I,J=int(H[s,0]),int(H[s,1])
        if not(0<=I<n[0] and 0<=J<n[1]): continue
        for k in range(0,len(zz),2):
            k0=int(np.ceil((zz[k]-lo[2])/h-.5)); k1=int(np.floor((zz[k+1]-lo[2])/h-.5))
            if k1>=0 and k0<n[2]: inside[I,J,max(k0,0):min(k1+1,n[2])]=True
    return inside
off=np.array([0,-158.04,70])
S=np.load('vox.npz')['inside'].copy()
for nm in ['Clean_Head','Clean_Ear_R_Smooth','Clean_Ear_L_Smooth']:
    d=np.load(nm+'.npz'); S|=voxel(d['V']-off,d['F']); print(nm)
import sys
r=float(sys.argv[1])
dil=ndimage.distance_transform_edt(~S,sampling=h)<=r
clo=~(ndimage.distance_transform_edt(dil,sampling=h)<=r)
clo=clo|S
air=~clo
lab,nl=ndimage.label(air)
b=np.unique(np.concatenate([lab[0].ravel(),lab[-1].ravel(),lab[:,0].ravel(),lab[:,-1].ravel(),lab[:,:,-1].ravel()]))
b=b[b>0]; outside=np.isin(lab,b)
# also everything below the box bottom counts: column bottoms
print('outside vox',outside.sum())
np.save('outside.npy',outside)
d=np.load('orig.npz'); V,F=d['V'],d['F']; cutf=np.load('cutf.npy')
T=V[F]; C=T.mean(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
outer=np.zeros(len(F),bool)
for step in (0.4,1.0,2.0,2.6):
    p=C+N*step; i=np.floor((p-lo)/h).astype(int); ok=((i>=0)&(i<n)).all(1)
    o=np.zeros(len(F),bool); o[ok]=outside[tuple(i[ok].T)]
    outer|=o
inbox=((C>lo+1)&(C<hi-1)).all(1)
outer=np.where(inbox,outer,True)&~cutf
outer&=np.load('outerf7.npy'); np.save('outerf9.npy',outer)
from scipy.spatial import cKDTree
P0=np.load('picks.npy'); print('pick->outer',cKDTree(C[outer]).query(P0)[0].round(2)); print('outer faces',outer.sum())
P=np.load('picks.npy')
exec(open('secfn.py').read())
fig,ax=plt.subplots(2,4,figsize=(24,12))
for i,x in enumerate([164,178,210,224]):
    a=ax[0,i]; I=int((x-lo[0])/h)
    a.imshow(outside[I].T,origin='lower',extent=[lo[1],hi[1],lo[2],hi[2]],cmap='Greys',alpha=.25)
    for s,k in sec(0,x,outer): s=np.array(s); a.plot(s[:,1],s[:,2],'b-' if k else 'r-',lw=.8)
    pp=P[np.abs(P[:,0]-x)<3]; a.plot(pp[:,1],pp[:,2],'go')
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_ylim(85,162); a.set_xlim(-30,55)
for i,z in enumerate([97,101,108,120]):
    a=ax[1,i]; K=int((z-lo[2])/h)
    a.imshow(outside[:,:,K].T,origin='lower',extent=[lo[0],hi[0],lo[1],hi[1]],cmap='Greys',alpha=.25)
    for s,k in sec(2,z,outer): s=np.array(s); a.plot(s[:,0],s[:,1],'b-' if k else 'r-',lw=.8)
    pp=P[np.abs(P[:,2]-z)<3]; a.plot(pp[:,0],pp[:,1],'go')
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(150,250); a.set_ylim(-30,55)
plt.tight_layout(); plt.savefig('cls9.png',dpi=65)
