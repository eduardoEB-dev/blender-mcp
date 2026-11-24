import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']
def tof(V): q=V-c; return np.c_[q@a,q@b,q@n]
d=np.load('orig.npz'); VO=tof(d['V']); FO=d['F']
e=np.load(sys.argv[1]); VE=tof(e['V']); FE=e['F']
path=np.load('seamR.npy'); SP=VO[path]
def sect(V,F,b0):
    T=V[F]; s=T[...,1]-b0; m=(s.min(1)<0)&(s.max(1)>0); T=T[m]; s=s[m]; segs=[]
    for t,ss in zip(T,s):
        pts=[]
        for i,j in [(0,1),(1,2),(2,0)]:
            if (ss[i]<0)!=(ss[j]<0): u=ss[i]/(ss[i]-ss[j]); p=t[i]+u*(t[j]-t[i]); pts.append([p[0],p[2]])
        if len(pts)==2: segs.append(pts)
    return segs
B0=[float(x) for x in sys.argv[3].split(',')]
fig,ax=plt.subplots(1,len(B0),figsize=(7*len(B0),7))
for x,b0 in zip(np.atleast_1d(ax),B0):
    x.add_collection(LineCollection(sect(VO,FO,b0),colors='k',linewidths=1.0))
    x.add_collection(LineCollection(sect(VE,FE,b0),colors='r',linewidths=1.0,linestyles='--'))
    m=np.abs(SP[:,1]-b0)<0.6; x.plot(SP[m,0],SP[m,2],'bo',ms=5)
    x.set_xlim(*[float(v) for v in sys.argv[4].split(',')]); x.set_ylim(*[float(v) for v in sys.argv[5].split(',')]); x.set_aspect('equal'); x.grid(alpha=.3); x.set_title(f'b={b0}')
plt.savefig(sys.argv[2],dpi=60)
