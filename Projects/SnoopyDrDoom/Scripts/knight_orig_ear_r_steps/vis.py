import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load('grid.npy')
d=np.load('orig.npz'); V=d['V']
fr=np.array(json.load(open('picks.json')))+[85,0,0]; bk=np.array(json.load(open('back.json')))+[85,0,0]
dd,_=cKDTree(V).query(fr); print('red pick dist to Original verts:',np.round(dd,2).tolist())
HO,HH=np.load('HO.npy'),np.load('HH.npy'); cov=HO-HH
fig,ax=plt.subplots(figsize=(10,10))
im=ax.pcolormesh(A,B,np.clip(cov,0,4),shading='auto',cmap='magma'); plt.colorbar(im)
ax.contour(A,B,HH,levels=np.arange(-6,14,1),colors='w',linewidths=0.4)
q=fr-c; sc=ax.scatter(q@a,q@b,c=dd<0.05,cmap='cool',s=18,edgecolor='k')
q=bk-c; ax.plot(q@a,q@b,'c.',ms=4)
ax.set_xlim(-14,20); ax.set_ylim(-22,22); ax.set_aspect('equal'); ax.grid(alpha=0.3); ax.set_title('cover (Original-Head), red picks: pink=on Original surface')
plt.savefig('vis.png',dpi=70)
