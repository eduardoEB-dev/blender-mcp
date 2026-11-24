# inward ring under seam: depth DEP along -(smoothed vertex normal), adaptive to local width
import numpy as np, sys
from scipy.spatial import cKDTree
DEP=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
d=np.load('orig.npz'); V,F=d['V'],d['F']; path=np.load('seamR.npy'); SP=V[path]
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
vn=np.zeros_like(V)
for k in range(3): np.add.at(vn,F[:,k],fn)
# average normals in 1mm ball around each seam vertex (crease -> bisector)
t=cKDTree(V); nrm=[]
for p in SP:
    ii=t.query_ball_point(p,1.0); m=vn[ii].sum(0); nrm.append(m/np.linalg.norm(m))
nrm=np.array(nrm)
for _ in range(10): nrm=np.roll(nrm,1,0)+2*nrm+np.roll(nrm,-1,0); nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)
# local width: distance from seam vertex to seam points far along loop (other side)
N=len(SP); idx=np.arange(N); dep=np.full(N,DEP)
for i in range(N):
    far=np.minimum(abs(idx-i),N-abs(idx-i))>15
    w=np.linalg.norm(SP[far]-SP[i],axis=1).min(); dep[i]=min(DEP,0.3*w)
R1=SP-dep[:,None]*nrm
np.savez('ring.npz',R1=R1,dep=dep,nrm=nrm)
print('ring depth min %.2f median %.2f'%(dep.min(),np.median(dep)))
