import numpy as np, sys
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
S=sys.argv[1]+'/'; R1,R2=2.0,3.5
f=np.load(S+'phf.npz'); phf,lo,H=f['phf'],f['lo'],float(f['H']); hf=np.load(S+'hf.npz'); Occ,dHead=hf['Occ'],hf['dHead']
o=np.load(S+'orig.npz'); V,F=o['v'],o['t']; lab=np.load(S+'flab.npy'); loop=np.load(S+'hloop.npy')
T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(fn,axis=1,keepdims=True); fn=fn/(ar+1e-12); fc=T.mean(1)
P=V[loop]; N=len(P)
# faces near each loop vert (within 1.2 mm), split by label
tr=cKDTree(fc); nH=np.zeros((N,3)); nD=np.zeros((N,3)); cH=np.zeros((N,3))
for i,p in enumerate(P):
    ids=np.array(tr.query_ball_point(p,1.2),dtype=int)
    h=ids[lab[ids]==1]; g=ids[lab[ids]!=1]
    nH[i]=(fn[h]*ar[h]).sum(0); nD[i]=(fn[g]*ar[g]).sum(0); cH[i]=fc[h].mean(0) if len(h) else p
nH/=np.linalg.norm(nH,axis=1,keepdims=True)+1e-12; nD/=np.linalg.norm(nD,axis=1,keepdims=True)+1e-12
def smooth(a,k=4):
    out=np.zeros_like(a)
    for s in range(-k,k+1): out+=np.roll(a,s,0)
    return out
Ps=smooth(P,6)/13; Tg=np.roll(Ps,-1,0)-np.roll(Ps,1,0); Tg/=np.linalg.norm(Tg,axis=1,keepdims=True)
dIn=-(nH+nD); dIn=smooth(dIn,4); dIn-= (dIn*Tg).sum(1,keepdims=True)*Tg; dIn/=np.linalg.norm(dIn,axis=1,keepdims=True)
m=np.cross(Tg,dIn); s=np.sign(((cH-P)*m).sum(1)); s[s==0]=1
print('sign flips raw',(s<0).sum(),'of',N); m*=np.where(smooth(s[:,None],6)[:,0]>=0,1,-1)[:,None]
ang=np.degrees(np.arccos(np.clip((nH*nD).sum(1),-1,1))); print('skin normal angle at seam pct',np.percentile(ang,[5,50,95]).round(0))
np.savez(S+'ribbon.npz',P=P,m=m,d=dIn)
# blend
sh=phf.shape; phs=ndi.gaussian_filter(phf,0.8)
lo_i=np.floor((P.min(0)-R2-lo)/H).astype(int).clip(0); hi_i=np.ceil((P.max(0)+R2-lo)/H).astype(int).clip(None,np.array(sh)-1)
idx=np.argwhere(np.ones(hi_i-lo_i+1,bool))+lo_i; q=lo+idx*H
lt=cKDTree(P); dist,j=lt.query(q,distance_upper_bound=R2); ok=np.isfinite(dist); idx,q,dist,j=idx[ok],q[ok],dist[ok],j[ok]
psi=((q-P[j])*m[j]).sum(1); w=np.clip((R2-dist)/(R2-R1),0,1)
cur=phs[tuple(idx.T)]; new=w*psi+(1-w)*cur
air=~Occ[tuple(idx.T)]; new=np.where(air,np.minimum(new,1.0-dHead[tuple(idx.T)]),new)
phs[tuple(idx.T)]=new
print('blended vox',len(idx))
v,t,_,_=marching_cubes(np.pad(phs,1,constant_values=-1),0); v=(v-1)*H+lo; t=t[:,::-1]
E=np.r_[t[:,[0,1]],t[:,[1,2]]]; nc,cl=connected_components(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(v),)*2),directed=False)
big=np.bincount(cl).argmax(); t=t[cl[t[:,0]]==big]; u,inv=np.unique(t,return_inverse=True); v=v[u]; t=inv.reshape(-1,3)
print('cutter',len(v),len(t),'comps',nc)
np.savez(S+'cutter.npz',v=v,t=t)
