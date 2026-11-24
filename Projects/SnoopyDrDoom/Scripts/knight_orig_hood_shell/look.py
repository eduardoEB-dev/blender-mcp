import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
B=np.load('tmp.npz'); V,F=B['V'],B['F']; P=np.load('picks.npy')
def view(ax,c,r,elev,azim):
    T=V[F]; C=T.mean(1); m=(np.abs(C-c)<r).all(1); T=T[m]
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    el,az=np.radians(elev),np.radians(azim); vd=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    sh=np.clip(np.abs(N@vd),0,1)*0.8+0.2
    pc=Poly3DCollection(T,facecolors=plt.cm.Greys_r(sh*0.9),edgecolors='none'); ax.add_collection3d(pc)
    pp=P[(np.abs(P-c)<r).all(1)]; ax.scatter(pp[:,0],pp[:,1],pp[:,2],c='r',s=30,depthshade=False)
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r); ax.view_init(elev,azim); ax.set_box_aspect((1,1,1))
fig=plt.figure(figsize=(20,10))
for k,(c,r,e,a) in enumerate([((172,0,104),14,20,-60),((172,0,104),14,60,-120),((218,22,108),14,20,-120),((218,22,108),14,50,-160)]):
    ax=fig.add_subplot(1,4,k+1,projection='3d'); view(ax,np.array(c),r,e,a)
plt.tight_layout(); plt.savefig('look.png',dpi=60)
