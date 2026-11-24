import numpy as np,shapely
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Polygon,MultiPoint
w=np.load('scratch/eye_patch_PlushDog.npz')['w'];pose=np.load('scratch/eye_pose_target.npz')
for side in ['L','R']:
 d=np.load('scratch/eye_patch_grid_'+side+'.npz');hit=np.load('scratch/eye_patch_samples_'+side+'.npy');loop=d['loop'];nb=len(loop);pts=d['pts'];n=d['n'];T=pose[side];R=T[:3,:3];nn=R@n;aa=R@d['e1'];bb=R@d['e2']
 eye=np.load('scratch/eye_contour_Eye'+side+'_black.npz')['w'];eye=eye@R.T+T[:3,3];back=np.max(eye@nn);poly=MultiPoint(np.c_[eye@aa,eye@bb]).convex_hull.buffer(.2)
 uv=np.c_[hit@aa,hit@bb];inside=shapely.contains_xy(poly,uv[:,0],uv[:,1]);dist=shapely.distance(shapely.points(uv),poly.boundary);weight=np.where(inside,1,np.clip(1-dist/2,0,1));weight=weight*weight*(3-2*weight)
 # Head seat meets the unchanged flat eye back with 0.2 mm glue clearance; fair the collar.
 depth_delta=(back+.2-hit@nn)/(n@nn);world=hit+(weight*depth_delta)[:,None]*n
 # The exact original perimeter is fixed, with a 1 mm collar transition.
 edge_dist=shapely.distance(shapely.points(pts),Polygon(pts[:nb]).boundary);t=np.clip(edge_dist/1,0,1);t=t*t*(3-2*t);world=hit+(world-hit)*t[:,None]
 delta=(w[loop]-world[:nb])@n;corr=RBFInterpolator(pts[:nb],delta,kernel='thin_plate_spline',smoothing=.0001)(pts);fade=np.clip(1-edge_dist/2,0,1);fade=fade*fade*(3-2*fade);world+= (corr*fade)[:,None]*n;world[:nb]=w[loop]
 np.save('scratch/eye_patch_world_'+side+'.npy',world)
 print(side,'max head patch displacement',np.linalg.norm(world-hit,axis=1).max(),'plane',back+.2)
