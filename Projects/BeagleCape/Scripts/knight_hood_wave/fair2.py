import numpy as np,sys
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
R=float(sys.argv[1]) if len(sys.argv)>1 else 2.5
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat'];n=len(W)
p=np.load('patch.npz');V=p['V'];T=p['F'];bid=p['bid'];nb=int(p['nb'])
mp=np.empty(len(V),int);mp[:nb]=bid;mp[nb:]=n+np.arange(len(V)-nb)
X=np.vstack([W,V[nb:]]);N=len(X)
off=np.r_[0,np.cumsum(lens)[:-1]]
# fan-triangulate existing near region only
c=np.array([W[flat[s]] for s in off])
near=np.linalg.norm(c-[398,12,97],axis=1)<60
tris=[]
for s,l,k in zip(off,lens,near):
    if not k: continue
    f=flat[s:s+l]
    for j in range(1,l-1): tris.append([f[0],f[j],f[j+1]])
Tm=mp[T];TT=np.vstack([np.array(tris),Tm])
E=np.vstack([TT[:,[0,1]],TT[:,[1,2]],TT[:,[2,0]]])
el=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
G=sp.coo_matrix((el,(E[:,0],E[:,1])),shape=(N,N)).tocsr();G=G.maximum(G.T)
D=dijkstra(G,indices=bid,limit=R,min_only=True)
reg=np.isfinite(D);reg[n:]=True
def cot(a,b,c):
    u=b-a;v=c-a;cr=np.linalg.norm(np.cross(u,v),axis=1);return np.einsum('ij,ij->i',u,v)/np.maximum(cr,1e-12)
P=X[TT];I,J,K=TT.T
ca=cot(P[:,0],P[:,1],P[:,2]);cb=cot(P[:,1],P[:,2],P[:,0]);cc=cot(P[:,2],P[:,0],P[:,1])
ca,cb,cc=[np.clip(x,0.05,5) for x in (ca,cb,cc)]
rows=np.r_[J,K,I];cols=np.r_[K,I,J];w=np.r_[ca,cb,cc]/2
Wm=sp.coo_matrix((w,(rows,cols)),shape=(N,N)).tocsr();Wm=Wm+Wm.T
Lc=sp.diags(np.asarray(Wm.sum(1)).ravel())-Wm
area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
M=np.bincount(TT.ravel(),np.repeat(area/3,3),minlength=N);M=np.maximum(M,1e-8)
L2=(Lc@sp.diags(1/M)@Lc).tocsr()
free=np.where(reg)[0];fx=np.where(~reg)[0]
Lff=L2[free][:,free].tocsc();Lfx=L2[free][:,fx]
Y=X.copy()
for k in range(3): Y[free,k]=spsolve(Lff,-Lfx@X[fx,k])
mv=np.linalg.norm(Y[:n]-X[:n],axis=1);print('R',R,'free',len(free),'existing max move',mv.max().round(3),'mean',mv[reg[:n]].mean().round(3),'>2mm',(mv>2).sum())
np.savez('faired.npz',Y=Y,Tm=Tm,n=n,reg=reg)
