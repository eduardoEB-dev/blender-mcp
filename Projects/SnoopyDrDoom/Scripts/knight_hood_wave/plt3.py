import numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import Polygon
d=np.load('shell.npz');W=d['W'];loop=np.load('loop.npy');ni=int(np.load('ninner.npy'))
P=W[loop];pg=Polygon(P[:,:2]);print('valid',pg.is_valid,'area',round(pg.area,1),'len',round(pg.length,1))
from shapely.validation import explain_validity;print(explain_validity(pg))
fig,a=plt.subplots(1,2,figsize=(22,8))
a[0].plot(*np.r_[P,P[:1]][:,:2].T,'k-',lw=.8);a[0].plot(P[:ni,0],P[:ni,1],'r-',lw=1.5);a[0].set_aspect('equal');a[0].grid(alpha=.3)
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
a[1].plot(s,P[:,2],'k.-',ms=2);a[1].axvline(s[ni-1]);a[1].set_title('z along loop')
plt.tight_layout();plt.savefig('p3.png',dpi=60)
