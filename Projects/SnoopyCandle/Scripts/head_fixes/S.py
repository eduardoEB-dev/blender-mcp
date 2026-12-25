# smooth shared head/body surface inside the neck outline (rim, tongue zone and back plane kept)
import numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as G, median_filter as M, label
from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
m=np.load("fix/um.npz"); X,Y,h,b=m["X"],m["Y"],m["h"],m["b"]; XX,YY=np.meshgrid(X,Y,indexing="ij"); pl=.63707*YY+169.5131
foot=np.isfinite(h)&np.isfinite(b)&(np.abs(h-b)<.02); foot=M(foot.astype(np.uint8),5)>0; L,n=label(foot); foot=L==np.bincount(L[L>0]).argmax()
front=foot&(h>pl+.02)&(YY<5); lab,n=label(front); front=lab==np.bincount(lab[lab>0]).argmax(); print("front cells",front.sum())
d=edt(front)*.5; tong=(XX>446)&(XX<479)&(YY<-42.5); dt=edt(~tong)*.5
F=(d>1.)&(dt>1.); free=(d>2.5)&(dt>2.5); S=M(h,3); 
# biharmonic fill (smooth, no ridges), rim values from the real surface
idx=-np.ones(F.shape,int); idx[free]=np.arange(free.sum()); K={(0,0):20,(1,0):-8,(-1,0):-8,(0,1):-8,(0,-1):-8,(1,1):2,(1,-1):2,(-1,1):2,(-1,-1):2,(2,0):1,(-2,0):1,(0,2):1,(0,-2):1}
I=np.argwhere(free); r=np.zeros(len(I)); ro,co,va=[],[],[]
known=np.where(front,S,np.nan); Sg=G(np.where(np.isfinite(known),known,0),1.)/np.maximum(G(np.isfinite(known)*1.,1.),1e-6)
for (di,dj),w in K.items():
    a=I+[di,dj]; k=idx[a[:,0],a[:,1]]; q=k>=0; ro.append(np.where(q)[0]); co.append(k[q]); va.append(np.full(q.sum(),float(w))); r[~q]-=w*Sg[a[~q,0],a[~q,1]]
N=S.copy(); bi=spsolve(coo_matrix((np.concatenate(va),(np.concatenate(ro),np.concatenate(co)))).tocsc(),r); N[free]=bi
# ease from true rim values to the fill
w=np.clip((np.minimum(d,dt)-1.)/1.5,0,1); N=np.where(F&~free,S*(1-w)+Sg*w,N)
print("change mm p5/50/95",np.percentile((N-S)[F],[0,5,50,95,100]).round(2),"range",np.nanmin(N[F]).round(2),np.nanmax(N[F]).round(2)); np.savez("fix/S.npz",X=X,Y=Y,N=N,S=S,F=F)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
f,a=p.subplots(1,3,figsize=(30,11))
for x,(R,v) in zip(a,((np.where(front,S,np.nan),(167,175)),(np.where(front,N,np.nan),(167,175)),(np.where(F,N-S,np.nan),(-2,2)))): q=x.pcolormesh(X,Y,R.T,cmap="jet",vmin=v[0],vmax=v[1]); f.colorbar(q,ax=x); x.set_aspect("equal"); x.set_ylim(-60,10); x.set_xlim(400,525); x.grid()
p.tight_layout(); p.savefig("fix/S.png",dpi=48)
