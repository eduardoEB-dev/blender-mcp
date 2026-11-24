import numpy as np,shapely
from shapely.geometry import MultiPoint
from scipy.optimize import least_squares
s=np.load('scratch/cheek_triangle_source.npz');w=s['w'];origin=s['pts'].mean(0);n=np.array([-.74,-.67,-.07]);n/=np.linalg.norm(n);e1=np.cross([0,0,1.],n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1);q=w-origin;uv=np.c_[q@e1,q@e2];depth=q@n;seed=s['ids'];core=MultiPoint(uv[seed]).convex_hull.buffer(.25);dist=shapely.distance(shapely.points(uv[s['local']]),core)
healthy=s['local'][(dist>.8)&(np.abs(depth[s['local']])<2)]
def basis(p):
 u,v=p.T;return np.c_[np.ones(len(p)),u,v,u*u,u*v,v*v]
B=basis(uv[healthy]);coef=np.linalg.lstsq(B,depth[healthy],rcond=None)[0];coef=least_squares(lambda c:B@c-depth[healthy],coef,loss='soft_l1',f_scale=.025).x
local=s['local'];dd=shapely.distance(shapely.points(uv[local]),core);weight=np.clip(1-dd/2.8,0,1);weight=weight**3*(weight*(weight*6-15)+10);weight[np.abs(depth[local])>1.6]=0
ids=local[weight>1e-7];weight=weight[weight>1e-7];target=basis(uv[ids])@coef;delta=(target-depth[ids])*weight;assert max(abs(delta))<1
u,v=uv[ids].T;du=coef[1]+2*coef[3]*u+coef[4]*v;dv=coef[2]+coef[4]*u+2*coef[5]*v;normals=n-du[:,None]*e1-dv[:,None]*e2;normals/=np.linalg.norm(normals,axis=1)[:,None]
np.savez('scratch/cheek_triangle_adjustment.npz',ids=ids,weight=weight,delta=delta,n=n,normals=normals,coef=coef,origin=origin,e1=e1,e2=e2)
print('healthy samples',len(healthy),'fit median/max residual',np.percentile(abs(B@coef-depth[healthy]),[50,100]),'adjusted vertices',len(ids),'displacement median/max',np.percentile(abs(delta),[50,100]))
print('six target corrections',[(int(i),float((basis(uv[[i]])@coef-depth[i])[0])) for i in seed])
