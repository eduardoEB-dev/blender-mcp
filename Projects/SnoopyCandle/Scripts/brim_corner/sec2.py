import sys,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
from matplotlib.collections import LineCollection
n,out=sys.argv[1:3]; D=eval(sys.argv[3]); lim=eval(sys.argv[4]); C=dict(cuff="tan",brim="orange",hat="g",head="k",earL="b"); F={k:(lambda d:d["c"][d["t"]])(np.load(f"{n}/{k}.npz")) for k in C}
def cut(v,a):
    u=np.array([np.cos(a),np.sin(a),0]); nn=np.array([-u[1],u[0],0]); q=v-[460,0,0]; h=q@nn; s=h>0; m=((s.sum(1)%3)>0)&((q@u).max(1)>30); q,h,s=q[m],h[m],s[m]; P=[]
    for i,j in((0,1),(1,2),(2,0)):
        x=s[:,i]!=s[:,j]; k=h[:,i]/np.where(x,h[:,i]-h[:,j],1); g=q[:,i]+k[:,None]*(q[:,j]-q[:,i]); g[~x]=np.nan; P.append(g)
    if not len(q): return np.zeros((0,2,2))
    P=np.array([r[~np.isnan(r[:,0])][:2] for r in np.stack(P,1)]).reshape(-1,2,3); return np.stack([P@u,P[:,:,2]],-1)
f,ax=p.subplots(2,6,figsize=(42,16))
for x,d in zip(ax.ravel(),D):
    for k in C: x.add_collection(LineCollection(cut(F[k],np.radians(d)),colors=C[k],lw=1.6))
    x.set_xlim(*lim[0]); x.set_ylim(*lim[1]); x.set_aspect("equal"); x.grid(); x.set_title(str(d))
p.tight_layout(); p.savefig(out,dpi=48)
