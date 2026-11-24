import numpy as np,shapely
from shapely.geometry import Polygon,MultiPoint
from scipy.interpolate import RBFInterpolator
s=np.load('scratch/cheek_triangle_source.npz');a=np.load('scratch/cheek_triangle_adjustment.npz');p=np.load('scratch/cheek_local_patch_source.npz');w=s['w'];q=w-a['origin'];uv=np.c_[q@a['e1'],q@a['e2']];depth=q@a['n'];loop=p['loop'];poly=Polygon(uv[loop]);print('patch area',poly.area,'valid',poly.is_valid,'bounds',poly.bounds);assert poly.is_valid
xx,vv=np.meshgrid(np.arange(poly.bounds[0],poly.bounds[2],.35),np.arange(poly.bounds[1],poly.bounds[3],.35));g=np.c_[xx.ravel(),vv.ravel()];g=g[shapely.contains_xy(poly,g[:,0],g[:,1])];g=g[shapely.distance(shapely.points(g),poly.boundary)>.12];pts=np.vstack([uv[loop],g]);u,v=pts.T;c=a['coef'];base=np.c_[np.ones(len(pts)),u,v,u*u,u*v,v*v]@c
bdu,bdv=uv[loop].T;residual=depth[loop]-np.c_[np.ones(len(loop)),bdu,bdv,bdu*bdu,bdu*bdv,bdv*bdv]@c
boundary=uv[loop];bn=np.load('scratch/cheek_boundary_normals.npy');deriv_u=-(bn@a['e1'])/(bn@a['n']);deriv_v=-(bn@a['e2'])/(bn@a['n']);area=np.sum(boundary[:,0]*np.roll(boundary[:,1],-1)-np.roll(boundary[:,0],-1)*boundary[:,1]);ghost=[];gh=[]
for k,xy in enumerate(boundary):
 tangent=boundary[(k+1)%len(boundary)]-boundary[(k-1)%len(boundary)];inward=np.array([-tangent[1],tangent[0]])*np.sign(area);inward/=np.linalg.norm(inward);delta=.4*inward;sample=xy+delta
 if not poly.contains(__import__('shapely').geometry.Point(sample)):continue
 u2,v2=sample;quad=np.array([1,u2,v2,u2*u2,u2*v2,v2*v2])@c
 ghost.append(sample);gh.append(depth[loop[k]]+deriv_u[k]*delta[0]+deriv_v[k]*delta[1]+c[3]*delta[0]**2+c[4]*delta[0]*delta[1]+c[5]*delta[1]**2-quad)
fit=RBFInterpolator(np.vstack([boundary,ghost]),np.r_[residual,gh],kernel='thin_plate_spline',smoothing=1e-10);distance=shapely.distance(shapely.points(pts),poly.boundary);blend=np.clip((distance-.7)/2.8,0,1);blend=1-blend**3*(blend*(blend*6-15)+10);height=base+blend*fit(pts);world=a['origin']+u[:,None]*a['e1']+v[:,None]*a['e2']+height[:,None]*a['n'];world[:len(loop)]=w[loop]
# Analytic normals of the actual smooth height field; use original cheek normals at the seam.
def H(q):
 U,V=q.T;quad=np.c_[np.ones(len(q)),U,V,U*U,U*V,V*V]@c;dis=shapely.distance(shapely.points(q),poly.boundary);f=np.clip((dis-.7)/2.8,0,1);f=1-f**3*(f*(f*6-15)+10);return quad+f*fit(q)
eps=.001;du=(H(pts+[eps,0])-H(pts-[eps,0]))/(2*eps);dv=(H(pts+[0,eps])-H(pts-[0,eps]))/(2*eps);normals=a['n']-du[:,None]*a['e1']-dv[:,None]*a['e2'];normals/=np.linalg.norm(normals,axis=1)[:,None];normals[:len(loop)]=bn
np.savez('scratch/cheek_local_patch.npz',uv=pts,world=world,loop=loop,faces=p['faces'],nb=len(loop),normals=normals);print('new grid nodes',len(g))
