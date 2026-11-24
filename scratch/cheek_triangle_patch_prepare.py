import numpy as np
from shapely.geometry import Polygon,Point
s=np.load('scratch/cheek_triangle_source.npz');a=np.load('scratch/cheek_triangle_adjustment.npz');w=s['w'].copy()
for i,d in zip(a['ids'],a['delta']):w[i]+=a['n']*d
q=w-a['origin'];uv=np.c_[q@a['e1'],q@a['e2']];bd=[9062,9107,9108,9103];p=Polygon(uv[bd]);print('quad area',p.area,'valid',p.is_valid,'fold vertex within quad',p.contains(Point(uv[9102])),'distance',p.distance(Point(uv[9102])))
xx,yy=np.meshgrid(np.arange(p.bounds[0],p.bounds[2],.35),np.arange(p.bounds[1],p.bounds[3],.35));g=np.c_[xx.ravel(),yy.ravel()]
import shapely
g=g[shapely.contains_xy(p,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),p.boundary)>.12];pts=np.vstack([uv[bd],g]);u,v=pts.T;c=a['coef'];depth=np.c_[np.ones(len(pts)),u,v,u*u,u*v,v*v]@c;world=a['origin']+pts[:,0,None]*a['e1']+pts[:,1,None]*a['e2']+depth[:,None]*a['n'];world[:4]=w[bd]
np.savez('scratch/cheek_triangle_patch.npz',uv=pts,world=world,boundary=bd,remove_vertex=9102)
print('clean patch grid',len(g))
