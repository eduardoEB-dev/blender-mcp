import numpy as np,shapely
from shapely.geometry import Polygon
s=np.load('scratch/under_nose_patch_source.npz');d=np.load('scratch/under_nose_patch_detail.npz');loop=np.load('scratch/under_nose_patch_loops.npz')['loop0'];w=s['w'];alpha=1.5
uv=np.c_[w[:,0],w[:,2]+alpha*w[:,1]];poly=Polygon(uv[loop]);assert poly.is_valid
x0,v0,x1,v1=poly.bounds;xx,vv=np.meshgrid(np.arange(x0,x1,.22),np.arange(v0,v1,.3));g=np.c_[xx.ravel(),vv.ravel()];g=g[shapely.contains_xy(poly,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),poly.boundary)>.06]
# Avoid new samples coinciding with existing constraints.
from scipy.spatial import cKDTree
old=d['verts'];dist=cKDTree(uv[old]).query(g)[0];g=g[dist>.05]
np.savez('scratch/under_nose_grid.npz',grid=g,alpha=alpha,uv=uv,loop=loop,old=old)
print('new grid vertices',len(g),'boundary',len(loop),'original patch vertices',len(old))
