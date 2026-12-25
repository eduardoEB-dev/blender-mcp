import numpy as np
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, median_filter as M
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
d=np.load("b6/s.npz"); th,S,H,O,zl=(d[k] for k in("th","S","H","O","zH")); print("nan",np.isnan(H).sum(),np.isnan(O).sum(),"rows",H.shape); ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); TT,SS=np.meshgrid(th,S,indexing="ij"); A=np.abs(SS)
O2=G1(M(O,(31,1)),14,axis=0,mode="nearest"); Hs=G1(M(H,(9,5)),5,axis=0,mode="nearest"); Hs=np.where(A>1.6,G1(Hs,1.5,axis=1,mode="nearest"),Hs)
lo=(S>-3.6)&(S<-1.7); hi=(S>1.7)&(S<3.6); a=G1(np.median((H-O2)[:,lo],1),25,mode="nearest"); b=G1(np.median((H-O2)[:,hi],1),25,mode="nearest"); m=ss((SS+1.7)/3.4); T=O2+a[:,None]*(1-m)+b[:,None]*m
v=ss((3.6-A)/1.9); T=T*v+Hs*(1-v)
w=ss((th-236.6)/3.5)*ss((378.4-th)/6); w=w[:,None]*ss((SS+7.4)/1.2)*ss((8.9-SS)/1.2); F=T*w+H*(1-w); e=np.abs(F-H); print("move pct50/95/99/max",np.percentile(e,[50,95,99,100]).round(3)); print("offset lo",a[::200].round(2),"hi",b[::200].round(2))
np.savez("b6/f.npz",th=th,S=S,zl=zl,F=F)
f,ax=p.subplots(2,7,figsize=(42,18))
for x,t in zip(ax.ravel(),(238,241,245,250,258,270,285,300,315,330,345,358,370,376)):
    j=np.argmin(abs(th-t)); x.plot(H[j],zl[j]+S,"g",lw=2); x.plot(F[j],zl[j]+S,"b",lw=2); x.set_aspect("equal"); x.set_ylim(zl[j]-5,zl[j]+5); r=np.median(H[j]); x.set_xlim(r-3,r+3); x.grid(); x.set_title(str(t),fontsize=24)
p.tight_layout(); p.savefig("b6/f.png",dpi=42)
