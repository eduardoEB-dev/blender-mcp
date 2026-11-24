"""Extract a closed, positive-inside distance field (Seam Cut Python env)."""
import sys,numpy as np
from skimage.measure import marching_cubes
d=np.load(sys.argv[1]);F=d['field'];h=float(d['h']);origin=d['origin']
F=np.pad(F,1,constant_values=-h*3)
V,T,_,_=marching_cubes(F,level=0,spacing=(h,h,h),allow_degenerate=False)
V+=origin-h
np.savez_compressed(sys.argv[2],V=V,F=T)
print('marching mesh',len(V),len(T))
