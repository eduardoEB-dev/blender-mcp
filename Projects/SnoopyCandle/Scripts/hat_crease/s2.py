import sys,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
from matplotlib.collections import LineCollection
tag=sys.argv[1]; L=eval(sys.argv[2]); n=np.array([-.55188,.83392,0]); T=np.array([.83392,.55188,0]); d0=-264.4429; a0=325.79
F={k:(lambda d:d["c"][d["t"]])(np.load(f"{tag}/{k}.npz")) for k in("hat","brim","head","earL")}; C=dict(hat="g",brim="orange",head="k",earL="b")
f,ax=p.subplots(3,6,figsize=(42,24))
for x,a in zip(ax.ravel(),L):
    for k in F:
        q=F[k]; h=q@T-a0-a; s=h>0; m=(s.sum(1)%3)>0; q,h,s=q[m],h[m],s[m]; P=[]
        for i,j in((0,1),(1,2),(2,0)): y=s[:,i]!=s[:,j]; w=h[:,i]/np.where(y,h[:,i]-h[:,j],1); g=q[:,i]+w[:,None]*(q[:,j]-q[:,i]); g[~y]=np.nan; P.append(g)
        if len(q): P=np.array([r[~np.isnan(r[:,0])][:2] for r in np.stack(P,1)]).reshape(-1,2,3); x.add_collection(LineCollection(np.stack([P@n-d0,P[:,:,2]],-1),colors=C[k],lw=1.8))
    x.set_xlim(-4,9); x.set_ylim(259,271); x.set_aspect("equal"); x.grid(); x.set_title(f"{a:.1f}",fontsize=24)
p.tight_layout(); p.savefig(f"nr/s2_{tag}.png",dpi=42)
