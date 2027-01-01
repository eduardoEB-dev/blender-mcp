import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load('orig.npz'); V,F=d['V'],d['F']
o2=np.load('outerf2.npy')
T=V[F]; C=T.mean(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
R=C[:,:2]-np.array([200,5.]); R/=np.linalg.norm(R,axis=1)[:,None]
rad=(N[:,:2]*R).sum(1)
outer=np.load('outerf7.npy')
P=np.load('picks.npy')
exec(open('secfn.py').read())
fig,ax=plt.subplots(2,5,figsize=(30,12))
for i,x in enumerate([164,178,195,210,224]):
    a=ax[0,i]
    for s,k in sec(0,x,outer): s=np.array(s); a.plot(s[:,1],s[:,2],'b-' if k else 'r-',lw=.8)
    pp=P[np.abs(P[:,0]-x)<3]; a.plot(pp[:,1],pp[:,2],'go')
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_ylim(85,162); a.set_xlim(-30,55); a.grid(lw=.3)
for i,z in enumerate([95,101,108,120,135]):
    a=ax[1,i]
    for s,k in sec(2,z,outer): s=np.array(s); a.plot(s[:,0],s[:,1],'b-' if k else 'r-',lw=.8)
    pp=P[np.abs(P[:,2]-z)<3]; a.plot(pp[:,0],pp[:,1],'go')
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(150,250); a.set_ylim(-30,55); a.grid(lw=.3)
plt.tight_layout(); plt.savefig('cls7.png',dpi=60)
