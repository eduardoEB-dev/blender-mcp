import numpy as np
from shapely.geometry import Polygon
from scipy.spatial import ConvexHull
for name in ['EyeL_black','EyeR_black']:
 s=np.load('scratch/'+name+'_side_source.npz');w=s['w'];n=s['n'];e1=np.array([1.,0,0])-n*n[0];e1/=np.linalg.norm(e1);e2=np.cross(n,e1);uv=np.c_[w@e1,w@e2];edges=np.load('scratch/'+name+'_side_edges.npy');ad={}
 for a,b in edges:ad.setdefault(int(a),[]).append(int(b));ad.setdefault(int(b),[]).append(int(a))
 unused={tuple(sorted(map(int,e))) for e in edges};loops=[]
 while unused:
  a,b=next(iter(unused));seq=[a];prev=a;cur=b;unused.remove(tuple(sorted((a,b))))
  while cur!=seq[0]:
   seq.append(cur);cands=[v for v in ad[cur] if tuple(sorted((cur,v))) in unused]
   if not cands:break
   if len(cands)>1:
    direction=uv[cur]-uv[prev];cands.sort(key=lambda v:np.dot(uv[v]-uv[cur],direction)/(np.linalg.norm(uv[v]-uv[cur])+1e-30),reverse=True)
   nxt=cands[0];unused.remove(tuple(sorted((cur,nxt))));prev,cur=cur,nxt
  loops.append(seq)
 print(name,'loops',[(len(l),round(Polygon(uv[l]).area,3),np.ptp(uv[l],axis=0).round(2).tolist()) for l in loops if len(l)>2])
 np.savez('scratch/'+name+'_walk_loops.npz',**{'loop'+str(i):l for i,l in enumerate(loops)})
