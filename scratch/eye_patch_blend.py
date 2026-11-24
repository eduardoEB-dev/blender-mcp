import numpy as np,shapely
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Polygon
w=np.load('scratch/eye_patch_PlushDog.npz')['w']
for side in ['L','R']:
 d=np.load('scratch/eye_patch_grid_'+side+'.npz');hit=np.load('scratch/eye_patch_samples_'+side+'.npy');loop=d['loop'];nb=len(loop);pts=d['pts'];n=d['n'];delta=(w[loop]-hit[:nb])@n
 print(side,'boundary original/ref distance',np.percentile(delta,[0,50,100]))
 corr=RBFInterpolator(pts[:nb],delta,kernel='thin_plate_spline',smoothing=.0001)(pts)
 dist=shapely.distance(shapely.points(pts),Polygon(pts[:nb]).boundary);t=np.clip(1-dist/2,0,1);t=t*t*(3-2*t);world=hit+(corr*t)[:,None]*n;world[:nb]=w[loop]
 np.save('scratch/eye_patch_world_'+side+'.npy',world)
