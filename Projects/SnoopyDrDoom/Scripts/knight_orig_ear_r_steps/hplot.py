import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load('grid.npy')
fr=np.array(json.load(open('picks.json')))+[85,0,0]; bk=np.array(json.load(open('back.json')))+[85,0,0]
HO,HH=np.load('HO.npy'),np.load('HH.npy')
fig,ax=plt.subplots(1,3,figsize=(21,7))
for k,(M,t) in enumerate([(HO,'Original outer h'),(HH,'TMP_Head outer h'),(HO-HH,'Original - Head (hood cover)')]):
    im=ax[k].pcolormesh(A,B,M,shading='auto',cmap='viridis' if k<2 else 'magma',vmin=-12 if k<2 else 0,vmax=12 if k<2 else 6); plt.colorbar(im,ax=ax[k])
    for X,col in [(fr,'r'),(bk,'c')]: q=X-c; ax[k].plot(q@a,q@b,'.',color=col,ms=3)
    ax[k].set_aspect('equal'); ax[k].set_title(t)
plt.savefig('hmap.png',dpi=70)
