import sys; sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from scipy.spatial import cKDTree
D=load(); V=D['v0']; F=D['f0']; T,own=tris(F); nn,ar=tmetrics(V,T); c=V[T].mean(1)
EV=np.vstack([D['v3'],D['v4']]); kE=cKDTree(EV)
sel=(c[:,0]>455)&(c[:,0]<505)&(c[:,2]>222)&(c[:,2]<245)&(c[:,1]<-35)&(nn@a>0.0)
dE=kE.query(c)[0]
mx=dihedral(T,nn,sel)
idx=np.nonzero(sel)[0]
fig,ax=plt.subplots(2,1,figsize=(24,18))
for k,(val,lab,vm) in enumerate([(mx,'max dihedral',40),(np.minimum(dE,6),'dist to EyeR parts (mm, vert-approx)',6)]):
    pc=PolyCollection(P(V[T[idx]]),array=val[idx],cmap='turbo',clim=(0,vm),edgecolors='k',linewidths=0.1)
    ax[k].add_collection(pc); ax[k].set_aspect('equal'); ax[k].set_xlim(455,505); ax[k].set_ylim(180,200); plt.colorbar(pc,ax=ax[k],shrink=.6); ax[k].set_title(lab)
    ax[k].plot(*P(EV[::3]).T,',',color='m',alpha=.4)
    ax[k].grid(True,alpha=.4); ax[k].set_xticks(range(455,506,2)); ax[k].set_yticks(range(180,201,1))
plt.tight_layout(); plt.savefig(SD+'zoom.png',dpi=55)
