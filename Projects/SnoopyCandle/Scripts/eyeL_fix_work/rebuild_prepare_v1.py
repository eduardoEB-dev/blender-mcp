import numpy as np,shapely
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from scipy import ndimage as nd
from scipy.interpolate import RegularGridInterpolator
from pathlib import Path
W=Path('Projects/SnoopyCandle/Scripts/eyeL_fix_work');s=np.load(W/'rebuild_source.npz');p,f=s['p'],s['f'];t=p[f];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);polys=shapely.polygons(t[cross[:,2]>1e-7,:,:2]);shape=shapely.union_all(polys).buffer(0)
print('footprint',shape.geom_type,shape.area)
# Rebuild only beyond the pupil junction; overlap is hidden in unchanged source.
patch=shape.intersection(Polygon([(212,224),(233.5,228.0),(233.5,234.8),(212,228.7)])).simplify(.018,preserve_topology=True)
if patch.geom_type=='MultiPolygon':print('patch islands',len(patch.geoms))
R=[np.array(patch.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in patch.interiors]
loops=[]
for r in R:
 q=np.vstack([r,r[:1]]);ds=np.linalg.norm(np.diff(q,axis=0),axis=1);pts=[]
 for a,b,d in zip(q[:-1],q[1:],ds):pts.extend(a+(b-a)*np.arange(max(1,int(np.ceil(d/.30))))[:,None]/max(1,int(np.ceil(d/.30))))
 loops.append(np.array(pts))
bound=np.vstack(loops);xx,yy=np.meshgrid(np.arange(212,233.5,.35),np.arange(220,234.8,.35));G=np.c_[xx.ravel(),yy.ravel()];inside=shapely.contains_xy(patch,G[:,0],G[:,1]);G=G[inside];G=G[shapely.distance(shapely.points(G),patch.boundary)>.13];pts=np.vstack([bound,G])
r=np.load(W/'rebuild_rays.npz');H=r['H'];ids=nd.distance_transform_edt(~np.isfinite(H),return_distances=False,return_indices=True);filled=H[tuple(ids)];smooth=nd.gaussian_filter(filled,2.2)
# Clean new top, rather than moving the old sidewall triangles.
raw=RegularGridInterpolator((r['v'],r['u']),filled,bounds_error=False,fill_value=None)(pts[:,::-1]);sm=RegularGridInterpolator((r['v'],r['u']),smooth,bounds_error=False,fill_value=None)(pts[:,::-1])
u,v=pts.T;progress=np.clip((u-216.8)/(233.0-216.8),0,1);ease=progress**3*(10-15*progress+6*progress**2)
ref=np.load(W/'dome_reference.npz');xx=(u-230)/15;yy=(v-237)/15
dome=np.column_stack([xx**i*yy**j for i,j in ref['powers']])@ref['coef']
# Keep the entire recreated eyelid proud of the actual white dome.
# Round the cross section instead of lifting the old broad backing shelf.
profile=[]
for U,V in pts:
 section=shape.intersection(LineString([(U,220),(U,236)]))
 segments=list(section.geoms) if hasattr(section,'geoms') else [section]
 segments=[g for g in segments if g.geom_type=='LineString' and g.length>.3]
 expected=227+.32*(U-217)
 if segments:
  seg=min(segments,key=lambda g:abs((g.bounds[1]+g.bounds[3])*.5-expected))
  lo,hi=seg.bounds[1],seg.bounds[3];t=np.clip((V-lo)/max(hi-lo,.01),0,1);profile.append(np.sin(np.pi*t)**.7)
 else:profile.append(0)
profile=np.array(profile)
crown=dome+0.25+0.55*profile
extra=np.maximum(sm-crown,0);target=crown+extra*ease
# Fade reconstruction height to exact source at the far seam and upper ring.
weight=np.clip((233-u)/1.2,0,1)*np.clip((234.4-v)/1.4,0,1);weight=weight*weight*(3-2*weight)
height=raw+(target-raw)*weight
height=np.maximum(height,dome+0.25+0.15*profile)
np.savez(W/'rebuild_patch.npz',pts=pts,nb=np.array([len(l) for l in loops]),height=height,B=s['B'])
print('new patch points',len(pts),'boundary',len(bound),'height',height.min(),height.max())
