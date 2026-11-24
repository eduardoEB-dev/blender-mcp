import numpy as np,json,shapely
from pathlib import Path
from shapely.geometry import MultiPoint
W=Path('scratch/head_cluster_work');s=np.load(W/'audit_source.npz');m=np.load(W/'surface_metrics.npz');w=s['w'];tri=s['tri'];p=w[tri].mean(1);head=p[:,2]>160;main=s['component'][tri[:,0]]==int(s['main']);flag=head&main&(m['area']>.002)&(((m['angle']>10)&(m['quality']<.3))|(m['angle']>45));ear=((p[:,0]<203)&(p[:,1]>-52)&(p[:,2]>181))|((p[:,0]>284)&(p[:,1]>-34)&(p[:,2]>181));lower=p[:,2]<190;groove=(abs(p[:,0]-242.86794)<2)&(p[:,2]<215)&(p[:,2]>190);ids=np.where(flag&~ear&~lower&~groove)[0];np.save(W/'remaining_surface_candidates.npy',ids);print('upper surface candidates after ear/lower/groove exclusion',len(ids));print('bounds',p[ids].min(0),p[ids].max(0))
for label in json.load(open(W/'config.json')):
 a=np.load(W/(label+'_fit.npz'));seed=np.load(W/(label+'_seed.npz'));q=p-a['origin'];uv=np.c_[q@a['e1'],q@a['e2']];core=MultiPoint(a['uv'][seed['ids']]).convex_hull.buffer(.4);inside=shapely.contains_xy(core,uv[:,0],uv[:,1])&(abs(q@a['n'])<1);print(label,'remaining core suspect triangles',sum(flag&inside),'max normal discrepancy degrees',m['angle'][inside].max())
