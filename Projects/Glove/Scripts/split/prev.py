import numpy as np,struct,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def rd(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[80:84])[0]
    a=np.frombuffer(b[84:],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),count=n); return a['v'].reshape(-1,3,3)
fig,axs=plt.subplots(2,2,figsize=(12,12))
for col,name in enumerate('AB'):
    P=rd('GloveV2_Half%s.stl'%name)
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1); n/=A[:,None]+1e-12
    zc=P[:,:,2].mean(1); ov=(n[:,2]<-0.707)&(zc>0.3)
    for row,(view,ix) in enumerate([('top',[0,1]),('side',[0,2])]):
        ax=axs[row,col]
        o=np.argsort(P[:,:,2].mean(1) if view=='top' else -P[:,:,1].mean(1))
        light=np.clip(n@np.array([0.3,-0.4,0.86]),0,1)
        cols=np.c_[0.68*light+0.2,0.51*light+0.15,0.36*light+0.1]; cols[ov]=[1,0,0]
        if view=='top': o=o; 
        ax.add_collection(PolyCollection(P[o][:,:,ix],facecolors=cols[o],edgecolors='none'))
        ax.autoscale(); ax.set_aspect('equal'); ax.set_title('Half %s %s (red=overhang)'%(name,view))
plt.tight_layout(); plt.savefig('halves.png',dpi=70)
