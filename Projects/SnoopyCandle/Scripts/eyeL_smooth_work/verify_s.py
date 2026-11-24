import numpy as np
from scipy.spatial import cKDTree
from hf import c,u,v,nw
F=np.load('field_w.npz'); G=float(F['G']); U0=float(F['U0']); V0=float(F['V0'])
A=np.load('scene.npz'); B=np.load('scene_side.npz')
Va,Ta=A['head_v'],A['head_t']; Vb,Tb=B['head_v'],B['head_t']
tb=cKDTree(Vb); d,_=tb.query(Va)
p=Va[Ta]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]; fc=p.mean(1)
seatF=((fn[:,2]>0.97)&(fc[:,2]>255))|((fc[:,2]>259.5)&(fn@nw<0.2)&(fc[:,1]>-42))
S=np.zeros(len(Va),bool); S[Ta[seatF].ravel()]=True
X=Va-c; pu,pv=X@u,X@v; gi=np.clip(np.round((pu-U0)/G).astype(int),0,F['dE'].shape[0]-1); gj=np.clip(np.round((pv-V0)/G).astype(int),0,F['dE'].shape[1]-1)
dE=F['dE'][gi,gj]; inb=(np.abs(pu)<45)&(np.abs(pv)<45)
rim=inb&(dE<=0.8)&(np.abs(X@nw)<15)
far=np.linalg.norm(X,axis=1)>45
print('seat verts',S.sum(),'moved/removed >1e-4:',(d[S]>1e-4).sum(), 'max',d[S].max())
print('rim/socket verts (dE<=0.8)',rim.sum(),'moved/removed:',(d[rim]>1e-4).sum(),'max %.4f'%d[rim].max())
print('far verts (>45mm)',far.sum(),'changed',(d[far]>1e-6).sum())
k=rim&(d>1e-4); print('rim changed sample',np.c_[pu[k],pv[k],dE[k],d[k]][:15].round(3))
k=rim&(d>0.005); print('rim >0.005:',k.sum()); print(np.c_[Va[k],pu[k],pv[k],dE[k],(X@nw)[k],d[k]].round(3))
hd=np.load('hatdist.npy'); C=(hd<1.0)
print('hat contact verts (<1mm)',C.sum(),'moved >1e-4',(d[C]>1e-4).sum(),'max %.4f'%d[C].max())
low=S&(Va[:,2]<264.9); print('low seat+step verts',low.sum(),'moved>1e-4',(d[low]>1e-4).sum(),'max %.4f'%d[low].max())
# ear contact verts: eardist computed on EyeLWide verts; map via positions
W_=np.load('scene_wide.npz')['head_v']; ed=np.load('eardist_w.npy'); EC=W_[ed<1.0]
de,_=cKDTree(Vb).query(EC); print('ear contact verts',len(EC),'moved >1e-4',(de>1e-4).sum(),'max %.4f'%de.max())
dd,_=cKDTree(Va).query(Vb); print('new-mesh max distance from original surface verts %.2f'%dd.max())
