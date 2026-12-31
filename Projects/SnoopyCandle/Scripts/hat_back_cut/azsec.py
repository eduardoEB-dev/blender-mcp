import sys,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import LineCollection
from sec import sec
HF,CF,out=sys.argv[1:4]; azs=[int(a) for a in sys.argv[4].split(",")]
C=np.array([454.31,2.69,0]); G=lambda f:(lambda z:(z["v"],z["t"]))(np.load(f))
P=dict(Hat=(G(HF),"saddlebrown"),Cuff=(G(CF),"tab:orange"),Ear=(G("ok/EarL.npz"),"k"),EarR=(G("ok/EarR.npz"),"k"),Head=(G("ok/Head.npz"),"tab:blue"),Brim=(G("ok/Brim.npz"),"tab:green"))
f,a=plt.subplots(2,4,figsize=(28,16))
for x,az in zip(a.flat,azs):
    d=np.array([np.cos(np.radians(az)),np.sin(np.radians(az)),0]); n=np.array([-d[1],d[0],0])
    for k,((v,t),c) in P.items():
        s=sec(v,t,C,n)
        if len(s): r=(s-C)@d; m=(r>40).all(1); x.add_collection(LineCollection(np.stack([r[m],s[m][:,:,2]],-1),colors=c,lw=1.6))
    x.set_xlim(52,82); x.set_ylim(254,284 if len(sys.argv)<6 else 304); x.set_aspect("equal"); x.grid(alpha=.4); x.set_title(f"az {az}")
plt.tight_layout(); plt.savefig(out,dpi=55)
