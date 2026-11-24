import numpy as np,shapely,json
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon
sources=[np.load('scratch/'+n+'_approved_assembly.npz') for n in ['EyeL_black','EyeL_dome']]
a=np.load('scratch/eye_side_adjustment.npz');n=a['n'];e1=a['e1'];e2=a['e2'];points=[]
for s in sources:
 M=s['fitted_M'];points.append(s['co']@M[:3,:3].T+M[:3,3])
w=np.vstack(points);uv=np.c_[w@e1,w@e2];center=(uv.min(0)+uv.max(0))/2
K=720;t=np.arange(K)*2*np.pi/K;nn=np.c_[np.cos(t),np.sin(t)];raw=np.max((uv-center)@nn.T,axis=0);smooth=gaussian_filter1d(raw,3,mode='wrap');extra=float(np.max(raw-smooth))+.202;h=smooth+extra;hp=(np.roll(h,-1)-np.roll(h,1))/(4*np.pi/K)
outline=center+h[:,None]*nn+hp[:,None]*np.c_[-np.sin(t),np.cos(t)]
poly=Polygon(outline);assert poly.is_valid and poly.area>0
inside=shapely.contains_xy(poly,uv[:,0],uv[:,1]);assert inside.all();clearance=shapely.distance(shapely.points(uv),poly.boundary);assert clearance.min()>=.199,clearance.min()
d=w@n;back=d.max()+.2;forward=d.min()-25
verts=np.vstack([outline[:,0,None]*e1+outline[:,1,None]*e2+forward*n,outline[:,0,None]*e1+outline[:,1,None]*e2+back*n]);faces=[]
faces.append(list(range(K-1,-1,-1)));faces.append(list(range(K,2*K)))
for j in range(K):faces.append([j,(j+1)%K,(j+1)%K+K,j+K])
np.savez('scratch/eye_clearance_cutter.npz',world=verts,side=np.array(faces[2:]),K=K,n=n,back=back,forward=forward,outline=outline,minimum_clearance=clearance.min(),max_extra_support=extra)
print(json.dumps({'eye_projected_clearance_min_mm':float(clearance.min()),'back_clearance_mm':.2,'smooth_envelope_extra_mm':extra,'outline_samples':K}))
