# smooth implicit tongue (r^3 RBF through the original's visible tongue skin, continued behind the cheeks) -> mesh
import numpy as np,sys
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes,label
W=sys.argv[1]; d=np.load(W+"/skin.npz"); P,N=d['P'],d['N']; full=P.copy()
k=~((P[:,1]>-58)&(P[:,2]>180)); P,N=P[k],N[k]
U=d['U']; # non-tongue points: only real patches (chest, cheeks), not single stray verts on the tongue
ct=np.array([len(q) for q in cKDTree(U).query_ball_point(U,1.0)]); cs=np.array([len(q) for q in cKDTree(full).query_ball_point(U,1.0)]); U=U[ct>cs]; dn=cKDTree(U).query(P)[0]; k=dn>1.0; print("skin",len(P),"-> off the fillets",k.sum()); P,N=P[k],N[k]
tr0=cKDTree(P); nb=tr0.query_ball_point(P,.9); var=np.array([1-np.linalg.norm(N[q].mean(0)) for q in nb]); N=np.array([N[q].mean(0) for q in tr0.query_ball_point(P,.35)]); N/=np.linalg.norm(N,axis=1)[:,None]   # var = how sharp (groove)
rng=np.random.default_rng(1); o=rng.permutation(len(P)); tr=cKDTree(P); dead=np.zeros(len(P),bool); keep=[]
for i in o:
    if dead[i]: continue
    keep.append(i); dead[tr.query_ball_point(P[i],(.2 if var[i]>.03 else .9))]=True
A,B=P[keep],N[keep]; h=.6
X=[A];f=[np.zeros(len(A))]
for sg in(1,-1):
    Q=A+sg*h*B; ok=(tr0.query(Q)[0]>.93*h)&(var[keep]<.03); X.append(Q[ok]); f.append(np.full(ok.sum(),sg*h))
X=np.concatenate(X);f=np.concatenate(f)
print("centres",len(X),"groove pts",(var[keep]>.03).sum()); R=RBFInterpolator(X,f,kernel="cubic",smoothing=.02,neighbors=None)
s=.25; g=[np.arange(a,b,s) for a,b in((441,485),(-72,-38),(158,196))]; G=np.stack(np.meshgrid(*g,indexing="ij"),-1).reshape(-1,3).astype(float)
# evaluate coarse, refine with cubic zoom
c=1.2; gc=[np.arange(q[0],q[-1]+c,c) for q in g]; Gc=np.stack(np.meshgrid(*gc,indexing="ij"),-1); Fc=R(Gc.reshape(-1,3)).reshape(Gc.shape[:3])
from scipy.interpolate import RegularGridInterpolator
near=np.abs(RegularGridInterpolator(gc,Fc,bounds_error=False,fill_value=None)(G))<1.3
F=RegularGridInterpolator(gc,Fc,bounds_error=False,fill_value=None)(G); print("fine cells",near.sum()); F[near]=R(G[near]); F=F.reshape([len(q) for q in g])
np.savez_compressed(W+"/tfield.npz",F=F,x=g[0],y=g[1],z=g[2])
np.set_printoptions(linewidth=220,precision=1,suppress=True); print("front y | inside extent of z slice")
for z in range(162,196,3):
    q=F[:,:,int((z-158)/s)]<0; xi=np.nonzero(q.any(1))[0]; print(z,(g[0][xi[[0,-1]]].round(1),) if len(xi) else "-", [round(float(g[1][q[int((x-441)/s)].argmax()]),1) if q[int((x-441)/s)].any() else None for x in range(445,483,3)])
