# Offline: picks the Original_DogKnight faces for the collar copy (where original differs from Knight_Work, plus collar zone, minus Arm_L).
# Needs orig.npz/work.npz/arml.npz dumps (world coords, orig shifted -200 x). Output = knight_collar_faces.npy.
import numpy as np
from scipy.spatial import cKDTree
SP="C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6d989dd7-4daf-475a-bc6d-7dd9f4ea734f/scratchpad/"
o=np.load(SP+'orig.npz'); w=np.load(SP+'work.npz'); V,T=o['V'],o['T']; Vw,Tw=w['V'],w['T']
rng=np.random.default_rng(0)
def sample(V,T,lo,hi,d=0.12):
    t=T[((V[T].max(1)>lo)&(V[T].min(1)<hi)).all(1)]; a,b,c=V[t[:,0]],V[t[:,1]],V[t[:,2]]
    A=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1); n=np.ceil(A/d**2).astype(int)+1
    i=np.repeat(np.arange(len(t)),n); r=rng.random((len(i),2)); f=r.sum(1)>1; r[f]=1-r[f]
    return a[i]+r[:,:1]*(b-a)[i]+r[:,1:]*(c-a)[i]
lo=np.array([-40,-30,66.]); hi=np.array([40,20,102.])
S=sample(Vw,Tw,lo,hi); print('samples',len(S)); tw=cKDTree(S)
inb=((V>lo)&(V<hi)).all(1); idx=np.where(inb)[0]; d,_=tw.query(V[idx],k=1,workers=-1); D=np.full(len(V),0.); D[idx]=d
print('verts in box',len(idx),'pct>0.25',(d>.25).mean())
np.savez(SP+'dist.npz',D=D,inb=inb)
for z in (72,76,80,84,88,92,96):
    m=(np.abs(V[:,2]-z)<2)&(D>.25); print(z,m.sum(),V[m,0].min().round(1) if m.any() else '',V[m,0].max().round(1) if m.any() else '',V[m,1].min().round(1) if m.any() else '',V[m,1].max().round(1) if m.any() else '')

# ---- second stage ----
a=np.load(SP+'arml.npz'); Sa=sample(a['V'],a['T'],np.array([-40,-30,66.]),np.array([60,20,102.]),.2)
da,_=cKDTree(Sa).query(V,k=1,workers=-1)
# zone: front of figure, chest to neck
zone=(V[:,2]>74)&(V[:,2]<99)&(V[:,1]<14)&(V[:,0]>-33)&(V[:,0]<33)
broken=inb&zone&(D>.25)&(da>.4)
# collar + hood round it
e=((V-[1.5,-6,90])/[18,17,9.5]); coll=(e**2).sum(1)<1
seed=broken|(coll&zone)
tr=cKDTree(V[seed]); dg,_=tr.query(V,k=1,workers=-1)
grown=(dg<1.5)&zone&(da>.4)
Fm=grown[T].all(1); F=T[Fm]; print('faces',len(F))
# largest connected piece, by shared verts
n=len(V); r=np.r_[F[:,0],F[:,1]]; c=np.r_[F[:,1],F[:,2]]
nc,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(n,n)),directed=False)
sz=np.bincount(lab[F[:,0]],minlength=nc); keep=sz.argmax(); print('pieces',np.sort(sz)[-6:])
F=F[lab[F[:,0]]==keep]; print('kept',len(F))
v=V[np.unique(F)]; print(v.min(0).round(1),v.max(0).round(1))
np.save(SP+'cF.npy',F)
