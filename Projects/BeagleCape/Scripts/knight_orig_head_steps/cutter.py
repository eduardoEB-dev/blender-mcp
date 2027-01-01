import numpy as np, sys
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
S=sys.argv[1]+'/'; R=float(sys.argv[2]) if len(sys.argv)>2 else 4.0
f=np.load(S+'phi.npz'); phi,lo,H=f['phi'],f['lo'],float(f['H']); hf=np.load(S+'hf.npz'); Occ,dHead=hf['Occ'],hf['dHead']
hv=(phi>0)&Occ
er=ndi.distance_transform_edt(hv)*H>R
Der=ndi.distance_transform_edt(~er).astype(np.float32)*H
opf=np.maximum(R-Der,3.0-dHead)
phf=np.minimum(phi,opf).astype(np.float32)
lab,n=ndi.label(phf>0); seed=tuple(np.round((np.array([232,-20,118])-lo)/H).astype(int)); keep=lab==lab[seed]
phf=np.where(keep|(phf<=0),phf,-0.01).astype(np.float32)
print('head vox before/after',hv.sum(),(keep&Occ).sum(),'removed mm3',int((hv&~(keep&Occ)).sum()*H**3))
np.savez(S+'phf.npz',phf=phf,lo=lo,H=H)
phs=ndi.gaussian_filter(phf,0.8)   # soften voxel steps
v,t,_,_=marching_cubes(np.pad(phs,1,constant_values=-1),0); v=(v-1)*H+lo; t=t[:,::-1]
# keep largest component
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
E=np.r_[t[:,[0,1]],t[:,[1,2]]]; nc,cl=connected_components(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(v),)*2),directed=False)
big=np.bincount(cl).argmax(); kt=cl[t[:,0]]==big; t=t[kt]; u,inv=np.unique(t,return_inverse=True); v=v[u]; t=inv.reshape(-1,3)
print('cutter',len(v),len(t),'comps',nc, v.min(0).round(1), v.max(0).round(1))
np.savez(S+'cutter.npz',v=v,t=t)
