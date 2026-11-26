import pickle,sys; from lib2 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
fn=sys.argv[1] if len(sys.argv)>1 else 'patch_f.pkl'
D,V,PL=load_head(); c0,ax,b1,b2,R=frame(); P=pickle.load(open(SD+fn,'rb'))
V2=np.vstack([V,P['EBV'],P['NP']]); T=P['T']; nB=len(V)+len(P['EBV'])
n=np.cross(V2[T[:,1]]-V2[T[:,0]],V2[T[:,2]]-V2[T[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-15)[:,None]
# smooth reference normal: area-weighted avg of tri normals within 1.5 mm
cen=V2[T].mean(1)
from scipy.spatial import cKDTree
kd=cKDTree(cen); ar=0.5*np.linalg.norm(np.cross(V2[T[:,1]]-V2[T[:,0]],V2[T[:,2]]-V2[T[:,0]]),axis=1)
ns=np.zeros_like(n)
for i,nb in enumerate(kd.query_ball_point(cen,1.5)): m=(n[nb]*ar[nb,None]).sum(0); ns[i]=m/np.linalg.norm(m)
dev=np.degrees(np.arccos(np.clip((n*ns).sum(1),-1,1)))
th,rho,h,_=polar(V2,c0,ax,b1,b2,R)
fig,A=plt.subplots(2,1,figsize=(30,14))
for Ax,lo,hi in ((A[0],-168,-110),(A[1],-115,-45)):
    pc=PolyCollection([np.c_[th[t],rho[t]] for t in T],array=dev,cmap='magma_r',clim=(0,25),edgecolors='k',linewidths=.1); Ax.add_collection(pc)
    Ax.set_xlim(lo,hi); Ax.set_ylim(-0.3,3.8); Ax.grid(alpha=.3); plt.colorbar(pc,ax=Ax)
plt.tight_layout(); plt.savefig(SD+'ndev.png',dpi=40)
tr=th[T].mean(1); rr=rho[T].mean(1)
print('dev>10deg tris',(dev>10).sum(),'of',len(T)); 
for lo in range(-170,-40,10):
    m=(tr>=lo)&(tr<lo+10); 
    if m.any(): print('th %4d..%4d  dev p95 %5.1f  n>10 %3d  rho of worst %.2f'%(lo,lo+10,np.percentile(dev[m],95),(dev[m]>10).sum(),rr[m][np.argmax(dev[m])]))
