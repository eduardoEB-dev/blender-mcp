import numpy as np
from scipy import ndimage
from skimage.measure import marching_cubes
z=np.load('vox.npz'); inside,D,lo,h=z['inside'],z['D'],z['lo'],float(z['h'])
ZL=np.load('ZL.npy'); rem=np.load('rem.npy')
n=np.array(inside.shape)
zs=lo[2]+(np.arange(n[2])+.5)*h
din=ndimage.distance_transform_edt(~inside,sampling=h)
f=np.minimum(np.minimum(D-3.47, zs[None,None,:]-ZL[...,None]), 1.0-din).astype(np.float32)
lab,nl=ndimage.label(f>0); sz=ndimage.sum(f>0,lab,range(1,nl+1))
good=np.isin(lab,1+np.where(sz>=300)[0]); print('islands kept',(sz>=300).sum(),'of',nl)
f[~good]=np.minimum(f[~good],-0.01)
f=np.pad(f,1,constant_values=-1)
v,fa,_,_=marching_cubes(f,0.0,spacing=(h,h,h))
v=v-h+lo+h/2
# light taubin
from scipy.sparse import coo_matrix
E=np.concatenate([fa[:,[0,1]],fa[:,[1,2]],fa[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]])
A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(v),)*2).tocsr(); A.data[:]=1
deg=np.asarray(A.sum(1)).ravel()
for it in range(10):
    for lam in (0.5,-0.53): v=v+lam*(A@v/deg[:,None]-v)
print('verts',len(v),'faces',len(fa))
np.savez('cutter.npz',V=v,F=fa)
