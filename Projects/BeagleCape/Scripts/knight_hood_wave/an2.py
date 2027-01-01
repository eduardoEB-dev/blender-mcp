import numpy as np,json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=np.load('shell.npz');W=d['W']
bd=np.load('bd.npy');n=len(W)
g=coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n))
nc,lab=connected_components(g,directed=False)
A,B=[np.array(x) for x in json.load(open('picks.json'))]
kd=cKDTree(W)
ia=kd.query(A)[1];ib=kd.query(B)[1]
bv=np.unique(bd)
la=set(lab[ia][np.isin(ia,bv)]);print('A comps',la)
for L in la:
    vs=np.where(lab==L)[0];vs=vs[np.isin(vs,bv)]
    print(L,len(vs),W[vs].min(0).round(1),W[vs].max(0).round(1))
# sizes of all boundary comps
cs=[(np.isin(np.where(lab==L)[0],bv).sum(),L) for L in np.unique(lab[bv])]
cs.sort(reverse=True);print(cs[:10])
# B: distance from B to nearest boundary vert
kb=cKDTree(W[bv]);print('B->boundary',kb.query(B)[0].round(2))
print('A z range',A[:,2].min(),A[:,2].max())
