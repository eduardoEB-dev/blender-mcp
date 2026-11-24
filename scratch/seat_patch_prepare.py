import numpy as np,shapely
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
s=np.load('scratch/seat_patch_source.npz');w=s['w'];loop=np.load('scratch/seat_patch_loop.npy');a=1.5; norm=(1+a*a)**.5
uv=np.c_[w[:,0],(w[:,2]+a*w[:,1])/norm];bd=uv[loop];poly=Polygon(bd);assert poly.is_valid
# Boundary and nearby unchanged front skin provide position and slope constraints.
dist,ids=cKDTree(bd).query(uv)
m=(~s['inside'])&(dist<4)&(w[:,1]<-27)&(abs(w[:,1]-w[loop[ids],1])<6)
ix=np.where(m)[0];ix=ix[np.unique(np.round(uv[ix]/.65).astype(int),axis=0,return_index=True)[1]]
ix=np.unique(np.r_[ix,loop]);samples=uv[ix];h=w[ix,1]
fit=RBFInterpolator(samples,h,kernel='thin_plate_spline',smoothing=.06)
x0,v0,x1,v1=poly.bounds
xx,vv=np.meshgrid(np.arange(x0,x1,.65),np.arange(v0,v1,.65));g=np.c_[xx.ravel(),vv.ravel()]
g=g[shapely.contains_xy(poly,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),poly.boundary)>.2]
pts=np.vstack([bd,g]);height=fit(pts);height[:len(loop)]=w[loop,1]
world=np.c_[pts[:,0],height,pts[:,1]*norm-a*height]
np.savez('scratch/seat_clean_patch.npz',pts=pts,world=world,loop=loop,faces=s['faces'],boundary=len(loop),alpha=a,samples=len(ix))
print('samples',len(ix),'new grid',len(g),'height range',height.min(),height.max())
