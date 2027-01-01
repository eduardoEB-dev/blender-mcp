import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
d=np.load('orig.npz'); V,F=d['V'],d['F']
HV=np.load('Clean_Head.npz')['V']-np.array([0,-158.04,70])
dv,_=cKDTree(HV).query(V)
cutv=dv<0.3
cutf=cutv[F].all(1)
np.save('cutf.npy',cutf); print('cut faces',cutf.sum())
def sec(axis,val,mask):
    s=V[:,axis]-val; sf=s[F]; m=(sf.min(1)<0)&(sf.max(1)>0); out=[]
    for fi in np.where(m)[0]:
        f=F[fi];pts=[]
        for a,b in((0,1),(1,2),(2,0)):
            sa,sb=s[f[a]],s[f[b]]
            if (sa<0)!=(sb<0): t=sa/(sa-sb); pts.append(V[f[a]]+t*(V[f[b]]-V[f[a]]))
        if len(pts)==2: out.append((pts,mask[fi]))
    return out
fig,ax=plt.subplots(2,4,figsize=(24,12))
for i,x in enumerate([175,190,205,220]):
    a=ax[0,i]
    for s,c in sec(0,x,cutf): s=np.array(s); a.plot(s[:,1],s[:,2],'r-' if c else 'k-',lw=.8)
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_ylim(80,162); a.set_xlim(-30,60); a.grid(lw=.3)
for i,z in enumerate([95,110,130,145]):
    a=ax[1,i]
    for s,c in sec(2,z,cutf): s=np.array(s); a.plot(s[:,0],s[:,1],'r-' if c else 'k-',lw=.8)
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(150,250); a.set_ylim(-30,60); a.grid(lw=.3)
plt.tight_layout(); plt.savefig('cls.png',dpi=65)
