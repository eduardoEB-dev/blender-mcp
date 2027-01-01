import numpy as np, sys
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
RING=float(sys.argv[1])
d=np.load('strip1.npz'); X=d['v'].copy(); T=d['t']; sv=d['sv']; N=len(X)
ds,_=cKDTree(X[sv]).query(X)
reg=ds<=RING
loc=(ds[T]<RING+3).all(1); TT=T[loc]
def cot(a,b,c):
    u=b-a;v=c-a;return np.einsum('ij,ij->i',u,v)/np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1e-12)
P=X[TT];I,J,K=TT.T
cs=[np.clip(x,0.05,5) for x in (cot(P[:,0],P[:,1],P[:,2]),cot(P[:,1],P[:,2],P[:,0]),cot(P[:,2],P[:,0],P[:,1]))]
Wm=sp.coo_matrix((np.r_[cs[0],cs[1],cs[2]]/2,(np.r_[J,K,I],np.r_[K,I,J])),shape=(N,N)).tocsr();Wm=Wm+Wm.T
Lc=sp.diags(np.asarray(Wm.sum(1)).ravel())-Wm
area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
M=np.maximum(np.bincount(TT.ravel(),np.repeat(area/3,3),minlength=N),1e-4)
L2=(Lc@sp.diags(1/M)@Lc).tocsr()
inloc=np.zeros(N,bool); inloc[np.unique(TT)]=True
# free verts must have full 2-ring inside loc: require ds < RING and in loc
free=np.where(reg&inloc)[0]; fx=np.where(inloc&~reg)[0]
Lff=L2[free][:,free].tocsc(); Lfx=L2[free][:,fx]
Y=X.copy()
for k in range(3): Y[free,k]=spsolve(Lff,-Lfx@X[fx,k])
mv=np.linalg.norm(Y-X,axis=1); print('free',len(free),'max move',mv.max().round(3),'mean',mv[free].mean().round(3))
np.savez('final6.npz',v=Y,t=T)
