import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
d=np.load('wave.npz');W=d['W'];lens=d['lens'];flat=d['flat'];n=len(W);bd=np.load('wbd.npy');P=np.load('holepicks.npy')[1:]
g=sp.coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
off=np.r_[0,np.cumsum(lens)[:-1]]
fig,ax=plt.subplots(1,2,figsize=(22,9))
for a,(x0,x1,y0,y1) in zip(ax,[(378,392,-10,4),(400,426,-12,12)]):
    polys=[];zs=[]
    for s,l in zip(off,lens):
        f=flat[s:s+l];c=W[f].mean(0)
        if x0<c[0]<x1 and y0<c[1]<y1 and 88<c[2]<103: polys.append(W[f][:,:2]);zs.append(c[2])
    pc=PolyCollection(polys,array=np.array(zs),cmap='viridis',edgecolors='none');a.add_collection(pc);plt.colorbar(pc,ax=a)
    for L,col in [(15274,'r'),(51493,'m'),(220808,'k')]:
        for e in bd[lab[bd[:,0]]==L]: a.plot(W[e,0],W[e,1],col+'-',lw=1.2)
    a.plot(P[:,0],P[:,1],'co',ms=8);a.set_xlim(x0,x1);a.set_ylim(y0,y1);a.set_aspect('equal');a.grid(alpha=.3)
plt.tight_layout();plt.savefig('p5.png',dpi=60)
