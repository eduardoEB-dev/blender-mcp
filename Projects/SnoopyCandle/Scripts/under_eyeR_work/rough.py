import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
D=np.load(r'%s/parts.npz'%r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work',allow_pickle=True)
V=D['v0'];F=D['f0']
a=np.array([0,-0.913,0.407]);a/=np.linalg.norm(a)
e1=np.array([1.,0,0]); e2=np.cross(a,e1)  # screen right=x, up
e2=-e2 if e2[2]<0 else e2
# triangulate fan for metrics
tri=[];own=[]
for i,f in enumerate(F):
    f=f[f>=0]
    for k in range(1,len(f)-1): tri.append([f[0],f[k],f[k+1]]); own.append(i)
T=np.array(tri)
c=V[T].mean(1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ar=np.linalg.norm(n,axis=1)/2; nn=n/np.maximum(2*ar,1e-12)[:,None]
sel=(c[:,0]>450)&(c[:,0]<510)&(c[:,2]>218)&(c[:,2]<250)&(c[:,1]<-30)&(nn@a>-0.2)
# edge-neighbour max normal angle
from collections import defaultdict
ed=defaultdict(list)
for t in np.nonzero(sel)[0]:
    x=T[t]
    for k in range(3): ed[tuple(sorted((x[k],x[(k+1)%3])))].append(t)
mx=np.zeros(len(T))
for e,ts in ed.items():
    if len(ts)==2:
        ang=np.degrees(np.arccos(np.clip(nn[ts[0]]@nn[ts[1]],-1,1)))
        mx[ts[0]]=max(mx[ts[0]],ang); mx[ts[1]]=max(mx[ts[1]],ang)
# longest edge / aspect
L=np.stack([np.linalg.norm(V[T[:,k]]-V[T[:,(k+1)%3]],axis=1) for k in range(3)],1)
asp=L.max(1)**2/np.maximum(ar,1e-9)
idx=np.nonzero(sel)[0]
P=lambda X: np.stack([X@e1,X@e2],-1)
fig,ax=plt.subplots(1,2,figsize=(22,11))
for k,(val,lab,vm) in enumerate([(mx,'max dihedral deg',40),(np.log10(asp),'log10 aspect',2.5)]):
    pc=PolyCollection(P(V[T[idx]]),array=val[idx],cmap='turbo',clim=(0,vm),edgecolors='k',linewidths=0.05)
    ax[k].add_collection(pc); ax[k].set_aspect('equal'); ax[k].autoscale(); plt.colorbar(pc,ax=ax[k],shrink=.6); ax[k].set_title(lab)
    for j in [3,4]:
        E=D['v%d'%j]; ax[k].plot(*P(E[::7]).T,',',color='w',alpha=.3)
    ax[k].grid(True,alpha=.3)
plt.tight_layout(); plt.savefig(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/rough.png',dpi=70)
print(len(idx))
