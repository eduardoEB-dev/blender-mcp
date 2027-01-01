import numpy as np,json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat'];bd=np.load('bd.npy');n=len(W)
g=coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
eb=bd[lab[bd[:,0]]==10043]
A,B=[np.array(x) for x in json.load(open('picks.json'))]
off=np.r_[0,np.cumsum(lens)[:-1]]
polys=[];zs=[]
for s,l in zip(off,lens):
    f=flat[s:s+l];P=W[f]
    c=P.mean(0)
    if 360<c[0]<435 and -15<c[1]<40 and 85<c[2]<103: polys.append(P[:,:2]);zs.append(c[2])
fig,a=plt.subplots(figsize=(18,10))
pc=PolyCollection(polys,array=np.array(zs),cmap='viridis',edgecolors='none');a.add_collection(pc);plt.colorbar(pc)
for e in eb:a.plot(W[e,0],W[e,1],'k-',lw=1)
a.plot(A[1:,0],A[1:,1],'r.',ms=7);a.plot(B[:,0],B[:,1],'b.',ms=7)
a.set_xlim(360,435);a.set_ylim(-15,40);a.set_aspect('equal');a.grid(alpha=.3)
plt.tight_layout();plt.savefig('p2.png',dpi=60)
