import numpy as np,shapely
from shapely.geometry import Polygon
s=np.load('scratch/eye_patch_PlushDog.npz');w=s['w']
for side in ['L','R']:
 d=np.load('scratch/eye_patch_select_'+side+'.npz');bd=d['boundary'];adj={}
 for a,b in bd:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
 start=int(bd[0,0]);loop=[start];last=None;cur=start
 while True:
  nxt=next(x for x in adj[cur] if x!=last)
  if nxt==start:break
  loop.append(nxt);last,cur=cur,nxt
 assert len(loop)==len(bd)
 uv=np.c_[w@d['e1'],w@d['e2']];poly=Polygon(uv[loop]);assert poly.is_valid
 x0,y0,x1,y1=poly.bounds;xx,yy=np.meshgrid(np.arange(x0,x1,.5),np.arange(y0,y1,.5));g=np.c_[xx.ravel(),yy.ravel()];g=g[shapely.contains_xy(poly,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),poly.boundary)>.15]
 pts=np.vstack([uv[loop],g]);np.savez('scratch/eye_patch_grid_'+side+'.npz',pts=pts,loop=loop,e1=d['e1'],e2=d['e2'],n=d['n'],sel=d['sel'])
 print(side,len(loop),len(g))
