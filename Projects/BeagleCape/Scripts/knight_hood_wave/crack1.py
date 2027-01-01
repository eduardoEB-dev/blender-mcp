import numpy as np,sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
R=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
d=np.load('wave.npz');W=d['W'];lens=d['lens'];flat=d['flat'];n=len(W);bd=np.load('wbd.npy')
g=sp.coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
vs=np.unique(bd[lab[bd[:,0]]==220808])
seed=vs[(W[vs,1]<-3)|(W[vs,0]>412)]
vs2=np.unique(bd[lab[bd[:,0]]==15274]);seeds=np.r_[seed,vs2]
off=np.r_[0,np.cumsum(lens)[:-1]]
C=np.add.reduceat(W[flat],off)/lens[:,None]
kd=cKDTree(W[seeds]);fd=kd.query(C)[0]
# face normals (newell)
Nn=np.zeros((len(lens),3))
for k in range(3):
    a=W[flat][:,(k+1)%3];b=W[flat][:,(k+2)%3]
nxt=flat.copy()
idx=np.arange(len(flat));st=np.repeat(off,lens);ln=np.repeat(lens,lens)
nxt=flat[st+(idx-st+1)%ln]
P=W[flat];Q=W[nxt]
cr=np.stack([(P[:,1]-Q[:,1])*(P[:,2]+Q[:,2]),(P[:,2]-Q[:,2])*(P[:,0]+Q[:,0]),(P[:,0]-Q[:,0])*(P[:,1]+Q[:,1])],1)
Nn=np.add.reduceat(cr,off);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12
dele=(fd<R)&(C[:,2]>93.0)
print('faces to delete',dele.sum(),'normal z pct',np.percentile(Nn[dele,2],[5,50,95]).round(2))
np.save('dele.npy',dele)
# new boundary
keep=~dele
E=np.c_[flat,nxt];fid=np.repeat(np.arange(len(lens)),lens)
Ek=E[keep[fid]];u,c=np.unique(np.sort(Ek,1),axis=0,return_counts=True);b=u[c==1]
near=cKDTree(W[seeds]).query(W[b[:,0]])[0]<R+3
bb=b[near];print('boundary edges near',len(bb))
g2=sp.coo_matrix((np.ones(len(bb)),(bb[:,0],bb[:,1])),shape=(n,n));nc2,l2=connected_components(g2,directed=False)
comps={};[comps.setdefault(l2[e[0]],[]).append(e) for e in bb]
for k,v in comps.items():
    v=np.array(v);vv=np.unique(v);dg=np.bincount(v.ravel(),minlength=n)[vv]
    print('comp',len(v),'edges deg>2',(dg>2).sum(),'deg1',(dg==1).sum(),W[vv].min(0).round(1),W[vv].max(0).round(1))
fig,ax=plt.subplots(1,2,figsize=(22,9))
for a,(x0,x1,y0,y1) in zip(ax,[(378,392,-10,4),(400,426,-12,12)]):
    for e in bb: a.plot(W[e,0],W[e,1],'k-',lw=1)
    a.set_xlim(x0,x1);a.set_ylim(y0,y1);a.set_aspect('equal');a.grid(alpha=.3)
plt.savefig('p6.png',dpi=60)
