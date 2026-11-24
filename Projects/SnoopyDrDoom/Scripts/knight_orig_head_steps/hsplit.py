import numpy as np, sys, json
from scipy import ndimage as ndi
S=sys.argv[1]+'/'; f=np.load(S+'hf.npz'); Occ,dHood,dHead,lo,H=f['Occ'],f['dHood'],f['dHead'],f['lo'],float(f['H'])
h=float(sys.argv[2]) if len(sys.argv)>2 else 3.8
V=np.load(S+'orig.npz')['v']; loop=np.load(S+'hloop.npy'); cl=V[loop]; cl=cl[cl[:,0]<221]
b=cl[cl[:,2]<112]; A=np.c_[b[:,0],b[:,1],np.ones(len(b))]; co,*_=np.linalg.lstsq(A,b[:,2],rcond=None)
print('bottom plane z = %.4f x + %.4f y + %.3f'%tuple(co),'resid',np.abs(A@co-b[:,2]).max().round(2),'n',len(b))
sh=Occ.shape; g=[lo[k]+np.arange(sh[k])*H for k in range(3)]
X,Y,Z=np.meshgrid(*g,indexing='ij',sparse=True)
zt=Z-(co[0]*X+co[1]*Y+co[2])
nc=np.array([201.92,4.09,95.97]); nn=np.array([-0.054,-0.117,0.992]); nn/=np.linalg.norm(nn)
rel=[X-nc[0],Y-nc[1],Z-nc[2]]; ax=rel[0]*nn[0]+rel[1]*nn[1]+rel[2]*nn[2]
r=np.sqrt(np.maximum(rel[0]**2+rel[1]**2+rel[2]**2-ax**2,0))
neck=np.minimum(8.0-r, ax+2)     # neck stub cylinder r8, from 2 below neck cap up
bound=np.maximum(zt,dHood-dHead)
C=dHood-np.minimum(h,dHead)
phi=np.minimum(C,bound)
air=np.where(Occ,10.0,1.0-dHead)   # in air: only 1 mm beyond head skin
phi=np.minimum(phi,air).astype(np.float32)
lab,nl=ndi.label(phi>0); fs=np.zeros(sh,bool)
seed=np.round((np.array([232,-20,118])-lo)/H).astype(int)
k=lab[tuple(seed)]; print('components',nl,'seed comp',k)
sizes=ndi.sum(np.ones(sh),lab,range(1,nl+1)); print('largest',sorted(sizes.astype(int))[-5:])
keep=lab==k
phi=np.where(keep|(phi<=0),phi,-0.01).astype(np.float32)
headvox=keep&Occ; print('head solid vox',headvox.sum(),'= %.0f mm3'%(headvox.sum()*H**3),'hood+rest',(Occ&~keep).sum())
np.save(S+'keep.npy',keep)
np.savez(S+'phi.npz',phi=phi,lo=lo,H=H,plane=co,h=h)
