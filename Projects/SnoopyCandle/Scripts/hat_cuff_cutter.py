import numpy as np, sys
sys.path.insert(0,'../pylib')
import manifold3d as m3
from scipy.spatial import cKDTree
A=np.load('ChubbyBeagleV2_HatA.npz'); R=np.load('_SC_Rest.npz'); B=np.load('ChubbyBeagleV2_HatB.npz'); Br=np.load('ChubbyBeagleV2_Brim.npz')
v,t=A['V'],A['F']; c=v[t].mean(1)
def dense(X): return np.r_[X['V'],X['V'][X['F']].mean(1)]
dB=cKDTree(dense(B)).query(c)[0]; dBr=cKDTree(dense(Br)).query(c)[0]
cutf=(dB<0.1)|(dBr<0.1); skinf=~cutf
print('cut faces cap',(dB<0.1).sum(),'brim',(dBr<0.1).sum())
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
def vn(mask):
    n=np.zeros_like(v)
    for k in range(3): np.add.at(n,t[mask,k],fn[mask])
    l=np.linalg.norm(n,axis=1); return n,l
ns,ls=vn(skinf); nc,lc=vn(cutf); onskin=ls>0; oncut=lc>0
ns[onskin]/=ls[onskin,None]; nc[oncut]/=lc[oncut,None]
mR=m3.Manifold(m3.Mesh(R['V'].astype(np.float32),R['F'].astype(np.uint32)))
for OFF in (1.5,3.0):
    off=np.zeros_like(v); pure=onskin&~oncut; off[pure]=ns[pure]*OFF
    seam=onskin&oncut; p=ns[seam]-(ns[seam]*nc[seam]).sum(1)[:,None]*nc[seam]
    k=np.maximum((p*ns[seam]).sum(1),0.3); off[seam]=p/k[:,None]*OFF
    v2=v+off
    mc=m3.Manifold(m3.Mesh(v2.astype(np.float32),t.astype(np.uint32)))
    hat=mR-mc; cuff=mR^mc
    def sh(m):
        parts=m.decompose(); vols=sorted([round(p.volume(),1) for p in parts],reverse=True); return vols[:6],len(parts)
    print('OFF',OFF,mc.status(),'hat',sh(hat),'cuff',sh(cuff))
    np.savez(f'cutter_{OFF}.npz',v=v2,t=t)
