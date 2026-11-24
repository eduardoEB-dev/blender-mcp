import numpy as np,json,shapely
from pathlib import Path
from shapely.geometry import MultiPoint
from scipy.optimize import least_squares
W=Path('scratch/head_cluster_work');source=np.load(W/'source.npz');w=source['w']
for label in json.load(open(W/'config.json')):
 s=np.load(W/(label+'_seed.npz'));n=s['n'];origin=s['origin'];e1=np.cross([0,0,1.],n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1);q=w-origin;uv=np.c_[q@e1,q@e2];depth=q@n;local=s['local'];core=MultiPoint(uv[s['ids']]).convex_hull.buffer(.3);dist=shapely.distance(shapely.points(uv[local]),core);healthy=local[(dist>.8)&(abs(depth[local])<2)]
 def B(p):
  u,v=p.T;return np.c_[np.ones(len(p)),u,v,u*u,u*v,v*v]
 A=B(uv[healthy]);coef=np.linalg.lstsq(A,depth[healthy],rcond=None)[0];coef=least_squares(lambda c:A@c-depth[healthy],coef,loss='soft_l1',f_scale=.025).x
 mask=np.clip(1-dist/2.8,0,1);mask=mask**3*(mask*(mask*6-15)+10);mask[abs(depth[local])>1.6]=0;ids=local[mask>1e-7]
 np.savez(W/(label+'_fit.npz'),uv=uv,depth=depth,e1=e1,e2=e2,n=n,origin=origin,coef=coef,allowed=ids)
 print(label,'healthy samples',len(healthy),'local selected',len(ids),'sample fit median/max',np.percentile(abs(A@coef-depth[healthy]),[50,100]).round(4))
