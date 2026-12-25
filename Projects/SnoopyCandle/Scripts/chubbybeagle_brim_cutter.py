# Build brim cutter from ChubbyBeagle 3MF ref brim (obj 9): skin side pushed out OFF mm, cut faces kept exact.
# Input chubbybeagle_brim_work/brimref.npz (v world, t, d = dist to PlushHat). Output chubbybeagle_brim_work/cutter.npz
import numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,'chubbybeagle_brim_work')
OFF=1.5; TH=0.05
z=np.load(os.path.join(W,'brimref.npz')); v,t,d=z['v'],z['t'],z['d']
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])  # area-weighted
skinf=d[t].max(1)<=TH
def vn(mask):
    n=np.zeros_like(v)
    for k in range(3): np.add.at(n,t[mask,k],fn[mask])
    l=np.linalg.norm(n,axis=1); return n,l
ns,ls=vn(skinf); nc,lc=vn(~skinf)
onskin=ls>0; oncut=lc>0
ns[onskin]/=ls[onskin,None]; nc[oncut]/=lc[oncut,None]
off=np.zeros_like(v)
pure=onskin&~oncut
off[pure]=ns[pure]*OFF
seam=onskin&oncut
p=ns[seam]-(ns[seam]*nc[seam]).sum(1)[:,None]*nc[seam]
k=(p*ns[seam]).sum(1); k=np.maximum(k,0.3)  # normal component of p
off[seam]=p/k[:,None]*OFF
v2=v+off
np.savez(os.path.join(W,'cutter.npz'),v=v2,t=t)
print('skin faces',skinf.sum(),'cut faces',(~skinf).sum(),'seam verts',seam.sum(),'max off',np.linalg.norm(off,axis=1).max().round(2))
