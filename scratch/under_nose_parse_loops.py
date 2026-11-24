import numpy as np
from shapely.geometry import Polygon
s=np.load('scratch/under_nose_patch_source.npz');w=s['w'];ad={}
for a,b in s['bd']:ad.setdefault(int(a),[]).append(int(b));ad.setdefault(int(b),[]).append(int(a))
loops=[];remaining=set(ad)
while remaining:
 seed=next(iter(remaining));loop=[seed];prev=-1
 while True:
  nxt=next(v for v in ad[loop[-1]] if v!=prev)
  if nxt==seed:break
  prev=loop[-1];loop.append(nxt)
 remaining-=set(loop);loops.append(loop)
for i,l in enumerate(loops):
 p=Polygon(w[l][:,[0,2]]);print(i,len(l),'area',p.area,'valid',p.is_valid,'bounds',p.bounds)
np.savez('scratch/under_nose_patch_loops.npz',**{'loop'+str(i):l for i,l in enumerate(loops)})
