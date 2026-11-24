import numpy as np,json,shapely
from pathlib import Path
from shapely.geometry import Polygon
W=Path('scratch/head_cluster_work');s=np.load(W/'source.npz');w=s['w']
for label in json.load(open(W/'config.json')):
 a=np.load(W/(label+'_fit.npz'));p=np.load(W/(label+'_patch_source.npz'));loop=p['loop'];poly=Polygon(a['uv'][loop]);assert poly.is_valid
 xx,vv=np.meshgrid(np.arange(poly.bounds[0],poly.bounds[2],.35),np.arange(poly.bounds[1],poly.bounds[3],.35));g=np.c_[xx.ravel(),vv.ravel()];g=g[shapely.contains_xy(poly,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),poly.boundary)>.12];pts=np.vstack([a['uv'][loop],g]);np.savez(W/(label+'_grid.npz'),uv=pts,loop=loop,faces=p['faces'],nb=len(loop));print(label,'area',round(poly.area,2),'new grid vertices',len(g))
