import numpy as np
from shapely.geometry import Polygon
s=np.load('scratch/seat_patch_source.npz');w=s['w'];edges=s['bd'];ad={}
for a,b in edges:ad.setdefault(int(a),[]).append(int(b));ad.setdefault(int(b),[]).append(int(a))
loop=[int(edges[0,0])];prev=-1
while True:
 nxt=next(x for x in ad[loop[-1]] if x!=prev)
 if nxt==loop[0]:break
 prev=loop[-1];loop.append(nxt)
p=Polygon(w[loop][:,[0,2]])
print('loop',len(loop),'valid',p.is_valid,'area',p.area,'bounds',p.bounds)
from scipy.interpolate import RBFInterpolator
print('scipy ready')
np.save('scratch/seat_patch_loop.npy',loop)
