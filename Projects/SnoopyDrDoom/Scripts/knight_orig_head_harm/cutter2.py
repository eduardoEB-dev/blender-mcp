import numpy as np, scipy.sparse as sp
from skimage import measure
from scipy import ndimage
from scipy.sparse.csgraph import connected_components
C=0.3
f=np.load('field_0.3.npz'); ins=f['inside']; dA=f['dA'].astype(np.float64); dB=f['dB'].astype(np.float64); lo=f['lo']; h=float(f['h'])
U=np.load('U.npy').astype(np.float64)
air=dB/(dA+dB+1e-9)
Fd=np.where(ins,U,air)
Fp=np.pad(Fd,1,constant_values=0.0)
v,fa,_,_=measure.marching_cubes(Fp,C,spacing=(h,h,h))
v=v-h+lo
# faces outward from {F>C}: skimage gives gradient-descending orientation; fix later by volume sign
n=len(v); E=np.r_[fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]]
G=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n))
nc,lab=connected_components(G,directed=False); cnt=np.bincount(lab); big=cnt.argmax()
print('mc verts',n,'comps',nc,'biggest',cnt[big])
keep=lab==big; remap=-np.ones(n,int); remap[keep]=np.arange(keep.sum())
v=v[keep]; fa=remap[fa[keep[fa[:,0]]]]
# which verts are inside the solid (deep): trilinear of ins as float
def tri(M,P):
    q=(P-lo)/h; return ndimage.map_coordinates(M,q.T,order=1,mode='nearest')
insf=tri(ins.astype(np.float32),v); dmin=np.minimum(tri(f['dA'],v),tri(f['dB'],v))
w=np.ones(len(v))
# Taubin smoothing with weights
n=len(v); E=np.r_[fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]]; E=np.unique(np.sort(E,1),axis=0)
Adj=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr()
deg=np.asarray(Adj.sum(1)).ravel()
x=v.copy()
for it in range(60):
    for lam in (0.5,-0.53):
        L=Adj@x/deg[:,None]-x; x=x+lam*w[:,None]*L
print('moved max',np.linalg.norm(x-v,axis=1).max().round(3),'mean deep',np.linalg.norm(x-v,axis=1)[w>0.99].mean().round(3))
v=x
# orientation: signed volume positive => outward
T=v[fa]; vol=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
if vol<0: fa=fa[:,::-1]; vol=-vol
# boundary check
Es=np.sort(np.r_[fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]],1); _,ec=np.unique(Es,axis=0,return_counts=True)
print('cutter verts',len(v),'tris',len(fa),'vol',round(vol),'non-2 edges',(ec!=2).sum())
np.savez('cutter2.npz',v=v,f=fa)
