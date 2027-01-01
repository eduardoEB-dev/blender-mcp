import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
p=np.load('patch.npz');V=p['V'];F=p['F'];UV=p['UV']
fig,a=plt.subplots(2,1,figsize=(18,16))
pc=PolyCollection(V[F][:,:,:2],array=V[F][:,:,2].mean(1),cmap='viridis',edgecolors='k',linewidths=.1);a[0].add_collection(pc);plt.colorbar(pc,ax=a[0])
a[0].set_xlim(360,435);a[0].set_ylim(-12,35);a[0].set_aspect('equal')
# cross sections: v-lines at several u
for uc in np.linspace(5,110,12):
    m=np.abs(UV[:,0]-uc)<0.4;o=np.argsort(UV[m,1]);Q=V[m][o]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))]
    a[1].plot(s,Q[:,2]-Q[0,2]+uc/10,'.-',ms=2);a[1].text(s[-1],Q[-1,2]-Q[0,2]+uc/10,f'u{uc:.0f}')
    a[0].plot(Q[:,0],Q[:,1],'r-',lw=.6)
a[1].set_title('cross sections inner->outer (offset)');a[1].set_aspect('equal')
plt.tight_layout();plt.savefig('p4.png',dpi=55)
