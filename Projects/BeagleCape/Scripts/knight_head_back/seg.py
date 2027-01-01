import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
d=np.load('clean_head.npz'); v,t=d['v'],d['t']
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); fa=np.linalg.norm(fn,axis=1)/2; fn/=2*fa[:,None]+1e-30
# face adjacency
E=np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],axis=1); F=np.tile(np.arange(len(t)),3)
key=E[:,0].astype(np.int64)*len(v)+E[:,1]
o=np.argsort(key); ks=key[o]; same=ks[1:]==ks[:-1]
a=F[o][:-1][same]; b=F[o][1:][same]
cosd=(fn[a]*fn[b]).sum(1)
smooth=cosd>np.cos(np.radians(20))
G=sp.coo_matrix((np.ones(smooth.sum()),(a[smooth],b[smooth])),shape=(len(t),)*2)
nc,lab=connected_components(G,directed=False)
cen=v[t].mean(1)
# seed: face nearest to point on cut plane in +70 frame: (190,17-158,125+70)
seed=np.argmin(np.linalg.norm(cen-np.array([190,17-158.04,195]),axis=1))
L=lab[seed]; m=lab==L
print('seed n',fn[seed],'region faces',m.sum(),'area',fa[m].sum())
areas=np.bincount(lab,fa); top=np.argsort(-areas)[:8]
for k in top: print(k, round(areas[k],1), (lab==k).sum(), np.round((fn[lab==k]*fa[lab==k,None]).sum(0)/areas[k],2))
np.save('cutmask.npy',m)
