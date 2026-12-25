import numpy as np,sys
from skimage.measure import marching_cubes,label
W=sys.argv[1]; d=np.load(W+"/tfield.npz"); F=np.pad(d['F'],1,constant_values=2.0); s=float(d['x'][1]-d['x'][0])
L=label(F<0,connectivity=1); n=np.bincount(L.ravel()); n[0]=0; b=n.argmax(); print("blobs",sorted(n[n>0])[-4:]); F[(F<0)&(L!=b)]=.5
v,f,_,_=marching_cubes(F,0,spacing=(s,)*3,gradient_direction="ascent"); v+=np.array([d['x'][0],d['y'][0],d['z'][0]])-s; print(len(f),v.min(0),v.max(0)); np.savez(W+"/tmesh.npz",v=v,f=f)
