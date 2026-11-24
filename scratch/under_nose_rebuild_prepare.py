import numpy as np,json,shapely
from shapely.geometry import MultiPoint,Polygon
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
s=np.load('scratch/under_nose_patch_source.npz');d=np.load('scratch/under_nose_patch_detail.npz');g=np.load('scratch/under_nose_grid.npz');c=np.load('scratch/under_nose_fixed_segments.npz');w=s['w'];alpha=1.5;old=g['old'];loop=g['loop'];oldmap={int(v):i for i,v in enumerate(old)};nb=len(old)
base=np.vstack([w[old],c['world'],np.load('scratch/under_nose_grid_world.npy')]);uv=np.c_[base[:,0],base[:,2]+alpha*base[:,1]];uv[nb+len(c['world']):]=g['grid'];poly=Polygon(g['uv'][loop]);points=np.array(json.load(open('scratch/under_nose_user_coords.json')));roi=MultiPoint(np.vstack([points[:,[0,2]],points[:,[0,2]]-[0,2.8]])).convex_hull.buffer(1.5)
sel=(w[:,0]>230)&(w[:,0]<255)&(w[:,2]>202)&(w[:,2]<218)&(w[:,1]>-90)&(w[:,1]<-74.8);ids=np.where(sel)[0];groups={}
for i in ids:groups.setdefault(tuple(np.round(w[i,[0,2]]/.18).astype(int)),[]).append(i)
xy=np.array([np.mean(np.c_[w[ii,0],w[ii,2]+alpha*w[ii,1]],axis=0) for ii in groups.values()]);height=np.array([np.median(w[ii,1]) for ii in groups.values()]);from scipy.optimize import least_squares
# Fit a low-frequency muzzle surface with an explicit V groove, rejecting isolated pinches.
indices=np.where(sel & (s['near']>.04))[0];data=w[indices];cells={}
for i in indices:cells.setdefault(tuple(np.round(w[i,[0,2]]/.28).astype(int)),[]).append(i)
pp=np.array([np.median(w[ii],axis=0) for ii in cells.values()])
def basis(x,z):
 dx=(x-242.86794281)/6;dz=(z-212)/4;v=np.abs(dx)
 return np.c_[np.ones(len(x)),dx,dz,dx*dx,dx*dz,dz*dz,v,v*dz,v*dz*dz]
B=basis(pp[:,0],pp[:,2]);coef=np.linalg.lstsq(B,pp[:,1],rcond=None)[0];anchors=[w[int(i)] for i in d['creasepins']]
for i,j in d['keepedges']:
 for u in np.linspace(0,1,20):anchors.append(w[i]*(1-u)+w[j]*u)
anchors=np.array(anchors);Ba=basis(anchors[:,0],anchors[:,2]);coef=least_squares(lambda c:np.r_[B@c-pp[:,1],8*(Ba@c-anchors[:,1])],coef,loss='soft_l1',f_scale=.08).x
pred=base[:,1].copy()
for _ in range(35):pred=.5*pred+.5*(basis(uv[:,0],uv[:,1]-alpha*pred)@coef)
print('muzzle model sample median/p95 residual',np.percentile(abs(B@coef-pp[:,1]),[50,95]));xyworld=base[:,[0,2]];inside=shapely.contains_xy(roi,xyworld[:,0],xyworld[:,1]);distance=shapely.distance(shapely.points(xyworld),roi);q=np.clip(1-distance/3.5,0,1);q=q*q*q*(q*(q*6-15)+10);pd=shapely.distance(shapely.points(uv),poly.boundary);r=np.clip(pd/1.4,0,1);r=r*r*r*(r*(r*6-15)+10);weight=q*r;lower=np.clip((base[:,2]-202.5)/3.0,0,1);weight*=lower*lower*lower*(lower*(lower*6-15)+10);weight[[oldmap[int(i)] for i in d['creasepins']]]=0;weight[[oldmap[int(i)] for i in loop]]=0;weight[nb:nb+len(c['world'])]=0
world=base.copy();world[:,1]+=(pred-base[:,1])*weight;world[:,2]=uv[:,1]-alpha*world[:,1]
# Exact retained coordinates where the local blend is zero.
world[weight==0]=base[weight==0]
assert np.max(np.linalg.norm(world-base,axis=1))<.8
edges=[]
for a,b in zip(loop,np.roll(loop,-1)):edges.append([oldmap[int(a)],oldmap[int(b)]])
for a,b in d['keepedges']:edges.append([oldmap[int(a)],oldmap[int(b)]])
for j,a in enumerate(c['lower']):edges.append([oldmap[int(a)],nb+j])
np.savez('scratch/under_nose_rebuild.npz',uv=uv,world=world,old=old,edges=np.array(edges),loop=np.array([oldmap[int(i)] for i in loop]),faces=s['faces'],weight=weight,base=base)
print('patch nodes',len(uv),'old nodes adjusted',sum(weight[:nb]>0),'new nodes adjusted',sum(weight[nb:]>0),'max displacement',np.linalg.norm(world-base,axis=1).max())
