import numpy as np
from shapely.geometry import Polygon
d=np.load('shell.npz');W=d['W'];loop=list(np.load('loop.npy'));ni=int(np.load('ninner.npy'))
inner=loop[:ni];outer=loop[ni:]
P=W[outer]
# first outer vert on the rim return (x>422.5, y>-1) after the detour
k=[j for j in range(len(outer)) if P[j,0]>422.8 and P[j,1]>-0.5][0]
print('skip',k,'start rim at',P[k].round(2))
# also report detour verts that we drop
new=inner+outer[k:]
pg=Polygon(W[new][:,:2]);print('valid',pg.is_valid,round(pg.area,1))
from shapely.validation import explain_validity;print(explain_validity(pg))
np.save('loop2.npy',np.array(new))
