import numpy as np, sys
from skimage.measure import marching_cubes
from scipy import ndimage as ndi
f=np.load('fields6.npz'); F,o,h=f['F'],f['o'],float(f['h'])
F=np.pad(F,1,constant_values=5)
v,t,_,_=marching_cubes(F,0.0,spacing=(h,h,h))
v=v+o-h; t=t[:,::-1]  # outward winding check below
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']
vd=((v-T_)/s_)@R_
# winding check via signed volume
vol=np.einsum('ij,ij->i',vd[t[:,0]],np.cross(vd[t[:,1]],vd[t[:,2]])).sum()/6
if vol<0: t=t[:,::-1]; vol=-vol
print('M verts',len(vd),'tris',len(t),'vol mm3',round(vol,1))
np.savez('M6.npz',v=vd,t=t)
