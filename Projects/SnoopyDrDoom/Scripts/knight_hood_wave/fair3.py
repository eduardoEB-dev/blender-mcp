import numpy as np,sys
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
R=float(sys.argv[1])
d=np.load('w2.npz');X=d['W'];lens=d['lens'];flat=d['flat'];sel=d['sel'];N=len(X)
off=np.r_[0,np.cumsum(lens)[:-1]]
seedv=np.unique(np.concatenate([flat[s:s+l] for s,l,k in zip(off,lens,sel) if k]))
c=X[seedv].mean(0);cf=np.add.reduceat(X[flat],off)/lens[:,None]
near=np.linalg.norm(cf-c,axis=1)<40
tris=[]
for s,l,k in zip(off,lens,near):
    if k:
        f=flat[s:s+l];tris+= [[f[0],f[j],f[j+1]] for j in range(1,l-1)]
TT=np.array(tris)
E=np.vstack([TT[:,[0,1]],TT[:,[1,2]],TT[:,[2,0]]]);el=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
G=sp.coo_matrix((el,(E[:,0],E[:,1])),shape=(N,N)).tocsr();G=G.maximum(G.T)
D=dijkstra(G,indices=seedv,limit=R,min_only=True);reg=np.isfinite(D)
def cot(a,b,c):
    u=b-a;v=c-a;return np.einsum('ij,ij->i',u,v)/np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1e-12)
P=X[TT];I,J,K=TT.T
cs=[np.clip(x,0.05,5) for x in (cot(P[:,0],P[:,1],P[:,2]),cot(P[:,1],P[:,2],P[:,0]),cot(P[:,2],P[:,0],P[:,1]))]
Wm=sp.coo_matrix((np.r_[cs[0],cs[1],cs[2]]/2,(np.r_[J,K,I],np.r_[K,I,J])),shape=(N,N)).tocsr();Wm=Wm+Wm.T
Lc=sp.diags(np.asarray(Wm.sum(1)).ravel())-Wm
area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
M=np.maximum(np.bincount(TT.ravel(),np.repeat(area/3,3),minlength=N),0.02)
L2=(Lc@sp.diags(1/M)@Lc).tocsr()
# keep open-boundary verts fixed (other holes) unless in fill
u,cnt=np.unique(np.sort(E,1),axis=0,return_counts=True);bv=np.unique(u[cnt==1])
reg[bv]=False
free=np.where(reg)[0];fx=np.where(~reg)[0]
Y=X.copy();Lff=L2[free][:,free].tocsc();Lfx=L2[free][:,fx]
for k in range(3):Y[free,k]=spsolve(Lff,-Lfx@X[fx,k])
mv=np.linalg.norm(Y-X,axis=1);print('free',len(free),'max move',mv.max().round(2),'mean',mv[free].mean().round(3))
np.save('w2_Y.npy',Y)
