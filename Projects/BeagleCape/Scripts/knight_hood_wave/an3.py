import numpy as np,json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=np.load('shell.npz');W=d['W'];bd=np.load('bd.npy');n=len(W)
g=coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
eb=bd[lab[bd[:,0]]==10043]
deg=np.bincount(eb.ravel(),minlength=n);print('deg hist',np.bincount(deg[deg>0]))
hv=np.where(deg>2)[0];print('deg>2 verts',W[hv].round(1))
