import numpy as np,sys
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
R=float(sys.argv[1]) if len(sys.argv)>1 else 2.5
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat'];n=len(W)
p=np.load('patch.npz');V=p['V'];T=p['F'];bid=p['bid'];nb=int(p['nb'])
# map patch verts -> combined index
mp=np.empty(len(V),int);mp[:nb]=bid;mp[nb:]=n+np.arange(len(V)-nb)
X=np.vstack([W,V[nb:]]);N=len(X)
off=np.r_[0,np.cumsum(lens)[:-1]]
E=np.vstack([np.c_[flat[s:s+l],np.roll(flat[s:s+l],-1)] for s,l in zip(off,lens)])
Tm=mp[T];E2=np.vstack([Tm[:,[0,1]],Tm[:,[1,2]],Tm[:,[2,0]]])
EE=np.vstack([E,E2]);EE=np.unique(np.sort(EE,1),axis=0)
el=np.linalg.norm(X[EE[:,0]]-X[EE[:,1]],axis=1)
G=sp.coo_matrix((el,(EE[:,0],EE[:,1])),shape=(N,N)).tocsr();G=G+G.T
# geodesic from all patch verts (incl. seam) on combined mesh
src=np.unique(mp)
D=dijkstra(G,indices=bid,limit=R,min_only=True)
reg=np.isfinite(D);reg[n:]=True
# keep non-manifold-edge verts free too (they get faired)
free=np.where(reg)[0];print('R',R,'free verts',len(free),'existing moved',(reg[:n]).sum())
A=sp.coo_matrix((np.ones(len(EE)),(EE[:,0],EE[:,1])),shape=(N,N)).tocsr();A=A+A.T
deg=np.asarray(A.sum(1)).ravel()
L=sp.diags(1/np.maximum(deg,1))@(sp.diags(deg)-A)   # normalized uniform
L2=(L.T@L).tocsr()
fx=np.where(~reg)[0]
# restrict to neighbourhood to keep solve small
Lff=L2[free][:,free].tocsc();Lfx=L2[free][:,fx]
Y=X.copy()
for k in range(3): Y[free,k]=spsolve(Lff,-Lfx@X[fx,k])
mv=np.linalg.norm(Y[:n]-X[:n],axis=1);print('existing max move',mv.max().round(3),'mean moved',mv[reg[:n]].mean().round(3))
np.savez('faired.npz',Y=Y,Tm=Tm,n=n,reg=reg)
