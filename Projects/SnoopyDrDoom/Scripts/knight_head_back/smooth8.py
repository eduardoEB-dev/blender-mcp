import numpy as np, sys
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
sig=float(sys.argv[1]); out=sys.argv[2]
f=np.load('fields7.npz'); F,o,h=f['F'],f['o'],float(f['h'])
n0=(F<0).sum(); Fs=ndi.gaussian_filter(F,sig)
c=np.partition(Fs.ravel(),n0)[n0]
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']
zs=o[2]+h*np.arange(F.shape[2]); xs=o[0]+h*np.arange(F.shape[0]); ys=o[1]+h*np.arange(F.shape[1])
r2=R_[:,2]/s_; zw=(xs[:,None,None]-T_[0])*r2[0]+(ys[None,:,None]-T_[1])*r2[1]+(zs[None,None,:]-T_[2])*r2[2]
tt=np.clip((172.0-zw)/1.5,0,1); w=(tt*tt*(3-2*tt)).astype(np.float32)
Fs=w*F+(1-w)*(Fs-c); c=0.0
v,t,_,_=marching_cubes(np.pad(Fs,1,constant_values=Fs.max()),c,spacing=(h,h,h)); v=v+o-h
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']; vd=((v-T_)/s_)@R_
vol=np.einsum('ij,ij->i',vd[t[:,0]],np.cross(vd[t[:,1]],vd[t[:,2]])).sum()/6
if vol<0: t=t[:,::-1]
# keep largest component
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
n=len(vd); A=coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n))
_,lab=connected_components(A,directed=False); big=np.bincount(lab[t[:,0]]).argmax(); t=t[lab[t[:,0]]==big]
u=np.unique(t); r=-np.ones(n,int); r[u]=np.arange(len(u)); vd=vd[u]; t=r[t]
print('sigma',sig,'iso',round(c,3),'verts',len(vd),'tris',len(t),'vol',round(abs(vol),1))
np.savez(out,v=vd,t=t)
