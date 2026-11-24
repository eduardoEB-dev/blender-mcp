import numpy as np,json,shapely
from shapely.geometry import MultiPoint
from scipy.interpolate import RBFInterpolator
src=np.load('scratch/under_nose_patch_source.npz');w=src['w'];points=np.array(json.load(open('scratch/under_nose_user_coords.json')));uv=w[:,[0,2]]
sel=(w[:,0]>233)&(w[:,0]<251)&(w[:,2]>207.5)&(w[:,2]<218)&(w[:,1]>-83)&(w[:,1]<-74.8)
ids=np.where(sel)[0];groups={}
for i in ids:groups.setdefault(tuple(np.round(uv[i]/.18).astype(int)),[]).append(i)
xy=np.array([np.mean(uv[ii],axis=0) for ii in groups.values()]);height=np.array([np.median(w[ii,1]) for ii in groups.values()]);fit=RBFInterpolator(xy,height,kernel='thin_plate_spline',smoothing=.12,neighbors=min(70,len(xy)))
poly=MultiPoint(points[:,[0,2]]).convex_hull.buffer(.4)
inpoly=shapely.contains_xy(poly,uv[:,0],uv[:,1]);mask=np.zeros(len(w));roi=np.where(inpoly&(w[:,1]>-80.5)&(w[:,1]<-75)&(src['near']>.02))[0]
distance=shapely.distance(shapely.points(uv[roi]),poly.boundary);q=np.clip(distance/.75,0,1);q=q*q*(3-2*q);r=np.clip((src['near'][roi]-.02)/.45,0,1);r=r*r*(3-2*r);mask[roi]=q*r
# The lower continuation of the groove and all seated edges remain fixed.
mask[w[:,2]<211.4]=0;roi=np.where(mask>1e-7)[0];pred=fit(uv[roi]);delta=(pred-w[roi,1])*mask[roi]
assert np.max(abs(delta))<.8
# Surface derivatives supply stable normals on the old narrow triangles.
eps=.002;dx=(fit(uv[roi]+[eps,0])-fit(uv[roi]-[eps,0]))/(2*eps);dz=(fit(uv[roi]+[0,eps])-fit(uv[roi]-[0,eps]))/(2*eps)
np.savez('scratch/under_nose_adjustment.npz',ids=roi,delta_y=delta,weight=mask[roi],dx=dx,dz=dz,world_original=w)
print('samples',len(xy),'target_vertices',len(roi),'displacement_mm',np.percentile(abs(delta),[50,90,100]).round(4),'bounds',w[roi].min(0).round(3),w[roi].max(0).round(3))
