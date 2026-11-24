import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load('orig.npz'); V,F=d['V'],d['F']
cutf=np.load('cutf.npy')
T=V[F]; C=T.mean(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
c=np.array([205,2,118.])
outer=((N*(C-c)).sum(1)>0)&~cutf
np.save('outerf.npy',outer)
exec(open('secfn.py').read())
fig,ax=plt.subplots(2,4,figsize=(24,12))
for i,x in enumerate([175,190,205,220]):
    a=ax[0,i]
    for s,k in sec(0,x,outer): s=np.array(s); a.plot(s[:,1],s[:,2],'b-' if k else 'r-',lw=.8)
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_ylim(80,162); a.set_xlim(-30,60); a.grid(lw=.3)
for i,z in enumerate([95,110,130,145]):
    a=ax[1,i]
    for s,k in sec(2,z,outer): s=np.array(s); a.plot(s[:,0],s[:,1],'b-' if k else 'r-',lw=.8)
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(150,250); a.set_ylim(-30,60); a.grid(lw=.3)
plt.tight_layout(); plt.savefig('cls3.png',dpi=65)
