import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
X=np.load('tmp_fixed.npz'); V,F=X['V'],X['F']
L=np.load('leftpicks.npy'); M=np.array(json.load(open('mess.json')))-[200,0,0]
def view(ax,c,r,elev,azim,P):
    T=V[F]; C=T.mean(1); m=(np.abs(C-c)<r).all(1); T=T[m]
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    el,az=np.radians(elev),np.radians(azim); vd=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    sh=np.clip(N@vd,0,1)*0.75+0.2
    ax.add_collection3d(Poly3DCollection(T,facecolors=plt.cm.Greys_r(sh),edgecolors='none'))
    ax.scatter(P[:,0],P[:,1],P[:,2],c='r',s=8,depthshade=False)
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r); ax.view_init(elev,azim); ax.set_box_aspect((1,1,1)); ax.set_axis_off()
fig=plt.figure(figsize=(24,12))
cl=L.mean(0); cm=M.mean(0)
for k,(c,P,e,a) in enumerate([(cl,L,10,-90),(cl,L,-30,-60),(cl,L,40,-120),(cm,M,10,-90),(cm,M,-30,-150),(cm,M,40,-60)]):
    ax=fig.add_subplot(2,3,k+1,projection='3d'); view(ax,c,14,e,a,P); ax.set_title(('LEFT clean' if k<3 else 'RIGHT mess')+f' el{e} az{a}')
plt.tight_layout(); plt.savefig('look3.png',dpi=55)
