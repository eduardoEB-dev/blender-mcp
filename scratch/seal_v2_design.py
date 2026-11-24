import numpy as np
from scipy.optimize import isotonic_regression
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString
from shapely import make_valid
D=np.load('scratch/seal_v2_boundary.npz');P=D['P'];n=len(P);ctr=np.array([234.3,2.69]);start=np.argmin(np.abs(np.arctan2(P[:,1]-ctr[1],P[:,0]-ctr[0])-np.pi/2));P=np.roll(P,-start,axis=0);q=P[:,:2]-ctr
ang=np.unwrap(np.arctan2(q[:,1],q[:,0]));assert ang[-1]>ang[0]
# Remove reversals in the footprint while preserving cyclic order.
ds=np.linalg.norm(np.roll(P,-1,axis=0)-P,axis=1);u=np.r_[0,np.cumsum(ds[:-1])]/ds.sum()
a=isotonic_regression(ang).x;a=.98*a+.02*(ang[0]+u*2*np.pi)
# The projected seam has intersecting undercuts; use its principal enclosing region.
g=make_valid(Polygon(P[:,:2]));polys=[g] if g.geom_type=='Polygon' else [x for x in g.geoms if x.geom_type=='Polygon'];outer=Polygon(P[:,:2]).convex_hull
inner=outer.buffer(-3,resolution=32);assert inner.geom_type=='Polygon'
def ray_radius(poly,t):
 v=np.array([np.cos(t),np.sin(t)]);line=LineString([ctr,ctr+v*200]);z=poly.intersection(line)
 if z.geom_type=='LineString':coords=np.array(z.coords)
 else:coords=np.concatenate([np.array(x.coords) for x in z.geoms if x.geom_type=='LineString'])
 return np.max(np.linalg.norm(coords-ctr,axis=1))
# Front remains vertical; fade to a full round across both corner junctions.
deg=(np.degrees(a)+180)%360-180
front=np.clip(np.minimum(deg+126,18-deg)/12,0,1);front=front*front*(3-2*front)
r0=np.array([ray_radius(outer,t) for t in a]);r3=np.array([ray_radius(inner,t) for t in a]);r=r3*(1-front)+r0*front
E=np.c_[ctr+np.c_[np.cos(a),np.sin(a)]*r[:,None],np.full(n,264.98076293945312)]
# Smooth radius on a uniform angular grid, preserving strict cyclic order.
grid=np.linspace(a[0],a[0]+2*np.pi,4096,endpoint=False)
rv=np.interp(grid,np.r_[a,a[0]+2*np.pi],np.r_[r,r[0]])
rv=gaussian_filter1d(rv,3,mode='wrap')
r=np.interp(a,np.r_[grid,a[0]+2*np.pi],np.r_[rv,rv[0]])
E[:,:2]=ctr+np.c_[np.cos(a),np.sin(a)]*r[:,None]
assert Polygon(E[:,:2]).is_valid
H=P[:,2]-E[:,2];P1=P.copy();P1[:,2]-=.55228475*H
P2=E.copy();P2[:,:2]+=.55228475*(P[:,:2]-E[:,:2])
# Linear controls at the shallow front, cubic quarter-round at walls.
P1=(1-front[:,None])*P1+front[:,None]*(P+(E-P)/3)
P2=(1-front[:,None])*P2+front[:,None]*(P+2*(E-P)/3)
rows=[]
for t in np.linspace(0,1,17)[1:]:rows.append((1-t)**3*P+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*E)
rows=np.array(rows);assert rows[:,:,2].min()>264.9807
np.savez('scratch/seal_v2_target.npz',P=P,E=E,rows=rows,front=front)
print('bottom valid',Polygon(E[:,:2]).is_valid,'inset max',np.linalg.norm(E[:,:2]-P[:,:2],axis=1).max())

