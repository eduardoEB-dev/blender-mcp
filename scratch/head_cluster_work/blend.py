import numpy as np,json,shapely
from pathlib import Path
from shapely.geometry import Polygon,MultiPoint
W=Path('scratch/head_cluster_work');source=np.load(W/'source.npz');w=source['w']
for label in json.load(open(W/'config.json')):
 a=np.load(W/(label+'_fit.npz'));p=np.load(W/(label+'_grid.npz'));old=np.load(W/(label+'_samples.npz'));seed=np.load(W/(label+'_seed.npz'));uv=p['uv'];nb=int(p['nb']);poly=Polygon(uv[:nb]);core=MultiPoint(a['uv'][seed['ids']]).convex_hull.buffer(.3);distance=shapely.distance(shapely.points(uv),core);r=np.clip(1-distance/2.8,0,1);r=r**3*(r*(r*6-15)+10);db=shapely.distance(shapely.points(uv),poly.boundary);t=np.clip((db-.3)/1.2,0,1);t=t**3*(t*(t*6-15)+10);weight=r*t;u,v=uv.T;c=a['coef'];depth=np.c_[np.ones(len(uv)),u,v,u*u,u*v,v*v]@c;olddepth=(old['world']-a['origin'])@a['n'];height=olddepth+(depth-olddepth)*weight;world=a['origin']+u[:,None]*a['e1']+v[:,None]*a['e2']+height[:,None]*a['n'];world[:nb]=w[p['loop']]
 du=c[1]+2*c[3]*u+c[4]*v;dv=c[2]+c[4]*u+2*c[5]*v;normal=a['n']-du[:,None]*a['e1']-dv[:,None]*a['e2'];normal/=np.linalg.norm(normal,axis=1)[:,None];normal=old['normals']*(1-weight[:,None])+normal*weight[:,None];normal/=np.linalg.norm(normal,axis=1)[:,None];maximum=float(np.linalg.norm(world-old['world'],axis=1).max());assert maximum<.8
 np.savez(W/(label+'_ready.npz'),uv=uv,world=world,loop=p['loop'],faces=p['faces'],nb=nb,normals=normal,maximum=maximum);print(label,'maximum adjustment mm',round(maximum,5))
