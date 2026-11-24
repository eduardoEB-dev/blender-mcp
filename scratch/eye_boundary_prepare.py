import numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize
from scipy.spatial import ConvexHull
for name in ['EyeL_dome','EyeL_black','EyeR_dome','EyeR_black']:
 s=np.load('scratch/'+name+'_side_source.npz');w=s['w'];n=s['n'];e1=np.array([1.,0,0])-n*n[0];e1/=np.linalg.norm(e1);e2=np.cross(n,e1);uv=np.c_[w@e1,w@e2];bd=np.load('scratch/'+name+'_side_edges.npy')
 ps=list(polygonize([LineString(uv[e]) for e in bd]));print(name,'polygons',[(round(p.area,2),len(p.exterior.coords),len(p.interiors)) for p in ps])
 p=max(ps,key=lambda p:p.area);print('outer dims',np.ptp(np.array(p.exterior.coords),axis=0).round(2),'bounds',p.bounds)
