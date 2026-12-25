import json, numpy as np
from pathlib import Path
from scipy.spatial import ConvexHull
from scipy.optimize import differential_evolution
from scipy.spatial.transform import Rotation
root=Path('Projects/SnoopyCandle/STL/ChubbyBeagle/Current_Parts');p=root/'Body/PlushDog.stl'
a=np.fromfile(p,dtype=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]),offset=84)['v'].reshape(-1,3);v=np.unique(a,axis=0).astype(float);h=v[ConvexHull(v).vertices];h-=h.mean(0)
def fun(x):return np.ptp(h@Rotation.from_euler('xyz',x).as_matrix().T,axis=0).max()
r=differential_evolution(fun,[(-np.pi,np.pi)]*3,tol=1e-7,popsize=25,maxiter=400,seed=42)
print('BODY best cubical orientation',r.fun,'dimensions',np.ptp(h@Rotation.from_euler('xyz',r.x).as_matrix().T,axis=0),'angles',r.x)
print('max full-scale uniform A1 size fraction',180/r.fun)
