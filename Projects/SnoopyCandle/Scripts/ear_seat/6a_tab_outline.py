# smooth D-shaped outline of the right ear's top tab (flat back kept, corner to corner)
import numpy as np,sys
from scipy.signal import savgol_filter as sg
f=np.load("e7/ear/ER.npz"); v=f["c"][f["t"]]; z=268.5; h=v[:,:,2]-z; s=h>0; m=(s.sum(1)%3)>0; v,h,s=v[m],h[m],s[m]; o=[]
for i,j in((0,1),(1,2),(2,0)):
    x=s[:,i]!=s[:,j]; w=h[:,i]/np.where(x,h[:,i]-h[:,j],1); q=v[:,i]+w[:,None]*(v[:,j]-v[:,i]); q[~x]=np.nan; o.append(q)
P=np.array([r[~np.isnan(r[:,0])][:2,:2] for r in np.stack(o,1)])
xb=P[:,:,0].min(); bk=P.reshape(-1,2); bk=bk[bk[:,0]<xb+.25]; y0,y1=bk[:,1].min(),bk[:,1].max(); print("back x",xb.round(3),"y",y0.round(2),y1.round(2))
c=np.array([xb+4,(y0+y1)/2]); D=np.concatenate([P[:,0]+(P[:,1]-P[:,0])*t for t in np.linspace(0,1,12)[:,None,None]]); a=np.arctan2(D[:,1]-c[1],D[:,0]-c[0]); k=D[:,0]>xb+.3; D,a=D[k],a[k]; i=np.argsort(a); xl=bk[np.argmin(bk[:,1]),0]; xh=bk[np.argmax(bk[:,1]),0]; D=np.vstack([[xl,y0],D[i],[xh,y1]])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; g=np.r_[True,np.diff(s)>1e-6]; q=np.arange(0,s[-1],.2); C=np.stack([np.interp(q,s[g],D[g][:,i]) for i in(0,1)],1); C[-1]=[xh,y1]; raw=C.copy()
for _ in range(2): C=np.stack([sg(C[:,i],61,3,mode="interp") for i in(0,1)],1)
C[0]=[xl,C[0,1]]; C[-1]=[xh,C[-1,1]]; print("outline moved p50/p95/max",np.percentile(np.linalg.norm(C-raw,axis=1),[50,95,100]).round(3)); np.save("ear/tab.npy",C)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p; p.figure(figsize=(7,10)); p.plot(*raw.T,"r",lw=1); p.plot(*np.vstack([C,C[:1]]).T,"k",lw=1); p.axis("equal"); p.grid(); p.savefig("ear/tab.png",dpi=60)
