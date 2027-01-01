import numpy as np, json, time
from scipy.spatial import cKDTree
from scipy import ndimage
t0=time.time()
d=np.load('orig.npz'); V,F=d['V'],d['F']; outer=np.load('outerf9.npy')
h=0.3; lo=np.array([145.,-35.,82.]); hi=np.array([250.,55.,163.])
n=np.ceil((hi-lo)/h).astype(int); print('grid',n,n.prod()/1e6)
T=V[F]; keep=(T.max(1)[:,:2]>lo[:2]).all(1)&(T.min(1)[:,:2]<hi[:2]).all(1); T=T[keep]
# z-ray parity occupancy
xs=lo[0]+(np.arange(n[0])+.5)*h; ys=lo[1]+(np.arange(n[1])+.5)*h; zs=lo[2]+(np.arange(n[2])+.5)*h
x0=T[:,:,0].min(1); x1=T[:,:,0].max(1); y0=T[:,:,1].min(1); y1=T[:,:,1].max(1)
i0=np.ceil((x0-lo[0])/h-.5).astype(int); i1=np.floor((x1-lo[0])/h-.5).astype(int)
j0=np.ceil((y0-lo[1])/h-.5).astype(int); j1=np.floor((y1-lo[1])/h-.5).astype(int)
hits=[]
ni=np.maximum(i1-i0+1,0); nj=np.maximum(j1-j0+1,0)
for di in range(ni.max()):
  for dj in range(nj.max()):
    m=(di<ni)&(dj<nj)
    I=i0[m]+di; J=j0[m]+dj; t=T[m]
    px=lo[0]+(I+.5)*h+1.234e-4; py=lo[1]+(J+.5)*h+2.718e-4
    a,b,c=t[:,0],t[:,1],t[:,2]
    v0=b[:,:2]-a[:,:2]; v1=c[:,:2]-a[:,:2]; v2=np.stack([px,py],1)-a[:,:2]
    den=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; ok=np.abs(den)>1e-14
    u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/np.where(ok,den,1); w=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/np.where(ok,den,1)
    ins=ok&(u>=0)&(w>=0)&(u+w<=1)
    z=a[:,2]+u*(b[:,2]-a[:,2])+w*(c[:,2]-a[:,2])
    hits.append(np.stack([I[ins],J[ins],z[ins]],1))
H=np.concatenate(hits); print('hits',len(H),time.time()-t0)
inside=np.zeros(n,bool)
key=(H[:,0]*n[1]+H[:,1]).astype(np.int64); o=np.lexsort((H[:,2],key)); H=H[o]; key=key[o]
starts=np.r_[0,np.where(np.diff(key))[0]+1,len(key)]
odd=0
for s,e in zip(starts[:-1],starts[1:]):
    zz=H[s:e,2]
    if len(zz)%2: odd+=1; continue
    I,J=int(H[s,0]),int(H[s,1])
    if not(0<=I<n[0] and 0<=J<n[1]): continue
    for k in range(0,len(zz),2):
        k0=int(np.ceil((zz[k]-lo[2])/h-.5)); k1=int(np.floor((zz[k+1]-lo[2])/h-.5))
        if k1>=0 and k0<n[2]: inside[I,J,max(k0,0):min(k1+1,n[2])]=True
print('odd cols',odd,'solid vox',inside.sum(),time.time()-t0)
# distance to outer skin
To=V[F[outer]]; 
# sample points on outer faces
pts=[To.mean(1)]
for (a,b,c) in [(4,1,1),(1,4,1),(1,1,4)]: pts.append((a*To[:,0]+b*To[:,1]+c*To[:,2])/6)
for e in [(0,1),(1,2),(2,0)]: pts.append((To[:,e[0]]+To[:,e[1]])/2)
pts.append(To.reshape(-1,3)); S=np.concatenate(pts)
print('samples',len(S))
seed=np.zeros(n,bool); idx=np.floor((S-lo)/h).astype(int); ok=((idx>=0)&(idx<n)).all(1); seed[tuple(idx[ok].T)]=True
D=ndimage.distance_transform_edt(~seed,sampling=h).astype(np.float32)
# refine near iso
tr=cKDTree(S)
near=np.where((D>1.5)&(D<6))
P=lo+(np.stack(near,1)+.5)*h
dd,_=tr.query(P,workers=-1); D[near]=dd
print('refined',len(P),time.time()-t0)
np.savez_compressed('vox.npz',inside=inside,D=D,lo=lo,h=h)
