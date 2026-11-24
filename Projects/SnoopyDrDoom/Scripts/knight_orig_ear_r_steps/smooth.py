import numpy as np, scipy.sparse as sp, sys
from scipy.spatial import cKDTree
IT=int(sys.argv[1]) if len(sys.argv)>1 else 60; BAND=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
E=np.load('ear_fixed_r3.npz'); V,F,ns=E['V'].astype(float),E['F'],int(E['nskin'])
O=np.load('orig.npz'); VO=O['V']; path=np.load('seamR.npy'); SP=VO[path]
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
w=np.load('waypts.npz'); J=w['junc']; J3=c+J[:,0:1]*a+J[:,1:2]*b+J[:,2:3]*n; Fr=w['front']; F3=c+Fr[:,0:1]*a+Fr[:,1:2]*b+Fr[:,2:3]*n
rt=w['redtop']; R3=c+rt[:,0:1]*a+rt[:,1:2]*b+rt[:,2:3]*n
dj,_=cKDTree(J3).query(SP); df,_=cKDTree(np.r_[F3,R3]).query(SP)
jseam=SP[dj<df]                     # junction-side seam verts
skinv=np.zeros(len(V),bool); skinv[np.unique(F[:ns])]=True
dJ,_=cKDTree(jseam).query(V); dC,_=cKDTree(SP[dj>=df]).query(V)
free=(~skinv)|(dJ<BAND)
free&=~(dC<0.05)                    # crease seam verts fixed
print('verts',len(V),'free',free.sum(),'junction seam verts',len(jseam))
E_=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]
A=sp.coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(len(V),len(V))).tocsr(); A=((A+A.T)>0).astype(float)
deg=np.asarray(A.sum(1)).ravel(); L=sp.diags(1/deg)@A
V0=V.copy()
for it in range(IT):
    for lam in (0.5,-0.53):
        D=L@V-V; V[free]+=lam*D[free]
mv=np.linalg.norm(V-V0,axis=1); print('moved max %.2f mean(free) %.3f'%(mv.max(),mv[free].mean()))
np.savez('ear_smooth.npz',V=V,F=F,nskin=ns)
# body: same moves on matched verts
B=np.load('body_final.npz'); VB=B['V'].astype(float); FB=B['F']
d,i=cKDTree(VB).query(V0); m=d<2e-4; print('ear verts matched in body',m.sum(),'of',len(V0))
VB[i[m]]=V[m]; np.savez('body_smooth.npz',V=VB,F=FB)
