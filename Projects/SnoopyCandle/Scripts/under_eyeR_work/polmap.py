import sys; sys.path.insert(0,r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
D=load(); V=D['v0']; T,_=tris(D['f0']); nn,ar=tmetrics(V,T)
EV=np.vstack([D['v3'],D['v4']]); c0,ax,b1,b2=eyeframe(D['v3']); R=eyepolar(EV,c0,ax,b1,b2)
np.savez(SD+'frame.npz',c0=c0,ax=ax,b1=b1,b2=b2,R=R)
th,rho,h,r=topolar(V,c0,ax,b1,b2,R)
c=V[T].mean(1); thc,rhoc,hc,_=topolar(c,c0,ax,b1,b2,R)
sel=(thc>-185)&(thc<10)&(rhoc>-1.5)&(rhoc<8)&(np.abs(hc)<8)&((V[T]-c0)@ax).max(1).__gt__(-5)
mx=dihedral(T,nn,sel)
idx=np.nonzero(sel)[0]
TH=th[T[idx]]; RH=rho[T[idx]]
ok=(TH.max(1)-TH.min(1))<90
idx=idx[ok]
fig,axs=plt.subplots(3,1,figsize=(30,20))
for k,(val,lab,cl) in enumerate([(mx,'dihedral',(0,40)),(nn@ax,'n.ax',(-1,1)),(hc,'h along axis',(-4,3))]):
    pc=PolyCollection(np.stack([th[T[idx]],rho[T[idx]]],-1),array=val[idx],cmap='turbo',clim=cl,edgecolors='k',linewidths=0.08)
    axs[k].add_collection(pc); axs[k].set_xlim(-185,10); axs[k].set_ylim(-1.5,8); plt.colorbar(pc,ax=axs[k],shrink=.7); axs[k].set_title(lab); axs[k].grid(True,alpha=.4); axs[k].set_xticks(range(-180,11,10))
plt.tight_layout(); plt.savefig(SD+'polmap.png',dpi=45)
