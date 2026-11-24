import numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
d=np.load('wave.npz');W=d['W'];lens=d['lens'];flat=d['flat'];n=len(W)
P=np.array([[389.5654296875, 38.956138610839844, 70.95912170410156], [410.4077453613281, -9.831315040588379, 95.11309814453125], [409.2955627441406, -6.292004585266113, 94.96919250488281], [407.3886413574219, -5.6516828536987305, 95.77604675292969], [411.94476318359375, -9.45376205444336, 96.01103973388672], [383.7613830566406, -1.7364215850830078, 94.698486328125], [413.0412902832031, -8.303215980529785, 96.858154296875], [414.32000732421875, -8.287674903869629, 97.26753234863281], [415.432373046875, -7.026175022125244, 98.04837036132812]])
np.save('holepicks.npy',P)
off=np.r_[0,np.cumsum(lens)[:-1]]
E=np.vstack([np.c_[flat[s:s+l],np.roll(flat[s:s+l],-1)] for s,l in zip(off,lens)])
u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);bd=u[c!=2];np.save('wbd.npy',bd)
print('open',(c==1).sum(),'>2',(c>2).sum())
g=sp.coo_matrix((np.ones(len(bd)),(bd[:,0],bd[:,1])),shape=(n,n));nc,lab=connected_components(g,directed=False)
bv=np.unique(bd);kb=cKDTree(W[bv])
dd,ii=kb.query(P);print('pick->open edge dist',dd.round(2))
for L in sorted(set(lab[bv[ii]])):
    vs=bv[lab[bv]==L];e=bd[lab[bd[:,0]]==L]
    cc=np.unique(np.sort(E,1),axis=0,return_counts=True)
    print('comp',L,'verts',len(vs),'edges',len(e),W[vs].min(0).round(1),W[vs].max(0).round(1))
