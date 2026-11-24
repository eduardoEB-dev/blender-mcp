import numpy as np
from scipy.ndimage import gaussian_filter1d,minimum_filter1d
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon
from shapely.geometry import LineString
from shapely import distance,points
name='EyeL_black';s=np.load('scratch/'+name+'_side_source.npz');w=s['w'];n=s['n'];e1=np.array([1.,0,0])-n*n[0];e1/=np.linalg.norm(e1);e2=np.cross(n,e1);uv=np.c_[w@e1,w@e2];d=w@n
loops=np.load('scratch/'+name+'_walk_loops.npz');loop=max((loops[k] for k in loops.files if len(loops[k])>10),key=lambda l:Polygon(uv[l]).area)
bd=uv[loop];closed=np.vstack([bd,bd[:1]]);seg=np.linalg.norm(np.diff(closed,axis=0),axis=1);arc=np.r_[0,np.cumsum(seg)];total=arc[-1];tt=np.linspace(0,total,2048,endpoint=False)
raw=np.c_[np.interp(tt,arc,closed[:,0]),np.interp(tt,arc,closed[:,1])]
fair=gaussian_filter1d(raw,.65/(total/2048),axis=0,mode='wrap')
# Preserve the overall oval size and center while removing short contour bumps.
center=(raw.min(0)+raw.max(0))/2
fair=(fair-(fair.min(0)+fair.max(0))/2)*(np.ptp(raw,axis=0)/np.ptp(fair,axis=0))+center
fair=np.load('scratch/eye_bottom_target.npz')['curve']
edge=closed[1:]-closed[:-1];squared=np.maximum(np.sum(edge*edge,axis=1),1e-20)
relative=uv[:,None,:]-closed[None,:-1,:]
u=np.clip(np.sum(relative*edge[None,:,:],axis=2)/squared,0,1)
projected=closed[None,:-1,:]+u[:,:,None]*edge[None,:,:]
err=np.sum((uv[:,None,:]-projected)**2,axis=2);j=err.argmin(1);i=np.arange(len(uv));tparam=arc[j]+u[i,j]*seg[j];pnear=projected[i,j];closest=np.sqrt(err[i,j])
tparam[loop]=arc[:-1];pnear[loop]=uv[loop];closest[loop]=0
curve=CubicSpline(np.r_[tt,total],np.vstack([fair,fair[:1]]),axis=0,bc_type='periodic')
ids=np.floor(tparam/total*2048).astype(int)%2048;delta2=curve(tparam)-pnear
# Restrict deformation to the exterior wall, tapering before the detailed front rim.
bin_depth=np.full(2048,d.max());near=closest<.65
np.minimum.at(bin_depth,ids[near],d[near]);bin_depth=minimum_filter1d(bin_depth,81,mode='wrap');front=gaussian_filter1d(bin_depth,24,mode='wrap')
weight=np.clip((1.8-closest)/1.05,0,1);weight*=np.clip((d-front[ids]-.3)/1.5,0,1);weight=weight**2*(3-2*weight)
delta=weight[:,None]*(delta2[:,0,None]*e1+delta2[:,1,None]*e2)
# Pin all interior details and every frontmost perimeter vertex exactly.
allowed=weight>1e-7;delta[~allowed]=0
print('outer length',len(loop),'perimeter',total,'contour max displacement',np.linalg.norm(fair-raw,axis=1).max(),'changed',sum(allowed),'actual max displacement',np.linalg.norm(delta,axis=1).max(),'front depth',np.percentile(front,[0,50,100]))
tangent=curve(tparam,1)[:,0,None]*e1+curve(tparam,1)[:,1,None]*e2
analytic=np.cross(tangent,n);analytic/=np.linalg.norm(analytic,axis=1)[:,None]
radial=(curve(tparam)-fair.mean(0))[:,0,None]*e1+(curve(tparam)-fair.mean(0))[:,1,None]*e2
analytic[np.einsum('ij,ij->i',analytic,radial)<0]*=-1
np.savez('scratch/eye_side_adjustment.npz',delta=delta,allowed=allowed,loop=loop,uv=uv,contour_raw=raw,contour_fair=fair,e1=e1,e2=e2,n=n,analytic_normals=analytic,full_delta=(curve(tparam)-uv)[:,0,None]*e1+(curve(tparam)-uv)[:,1,None]*e2,weight=weight,closest=closest,tparam=tparam,total=total)
