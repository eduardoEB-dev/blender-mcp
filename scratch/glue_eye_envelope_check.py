import numpy as np,shapely
from shapely.geometry import Polygon
s=np.load('scratch/eye_side_adjustment.npz');n=s['n'];e1=s['e1'];e2=s['e2'];raw=s['contour_fair'];poly=Polygon(raw);print('curve valid',poly.is_valid,'area',poly.area)
# Convert parked contour into the fitted world frame.
old=np.load('scratch/EyeL_black_side_source.npz')['M'];new=np.load('scratch/EyeL_black_approved_assembly.npz')['fitted_M'];shift=new[:3,3]-old[:3,3];uvshift=np.array([shift@e1,shift@e2]);poly=Polygon(raw+uvshift)
for name in ['EyeL_black','EyeL_dome']:
 d=np.load('scratch/'+name+'_approved_assembly.npz');co=d['co'];M=d['fitted_M'];w=co@M[:3,:3].T+M[:3,3];uv=np.c_[w@e1,w@e2];outside=shapely.distance(shapely.points(uv),poly);print(name,'outside count',sum(outside>.001),'max',outside.max(),'q99',np.percentile(outside,[95,99,100]))
