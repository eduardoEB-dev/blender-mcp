# smooth ear_work.npz around picks (display offset +40 x). args: picks.json radius iters
import numpy as np, json, sys, scipy.sparse as sp
from scipy.spatial import cKDTree
pk,RAD,IT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); LAMS=(0.5,) if len(sys.argv)>4 and sys.argv[4]=='lap' else (0.5,-0.53)
d=np.load('ear_work.npz'); V,F=d['V'].astype(float),d['F']; ns=int(d['nskin'])
P=np.array(json.load(open(pk)))-[40,0,0]
dp,_=cKDTree(P).query(V); print('pick->ear nearest vert dist max %.3f'%cKDTree(V).query(P)[0].max())
w=np.clip(1-dp/RAD,0,1); w=w*w*(3-2*w)          # smooth falloff
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]
A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),len(V))).tocsr(); A=((A+A.T)>0).astype(float)
L=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
V0=V.copy()
for it in range(IT):
    for lam in LAMS:
        V+=lam*w[:,None]*(L@V-V)
mv=np.linalg.norm(V-V0,axis=1); print('verts affected',(w>0).sum(),'moved max %.2f'%mv.max())
np.savez('ear_cand.npz',V=V,F=F,nskin=ns,nS=0)
