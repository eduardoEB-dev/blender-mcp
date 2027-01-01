import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']
def tof(V): q=V-c; return np.c_[q@a,q@b,q@n]
d=np.load('orig.npz'); VO=tof(d['V']); FO=d['F']
h=np.load('head.npz'); VH=tof(h['v']); FH=h['t']
fr=tof(np.array(json.load(open('picks.json')))+[85,0,0]); bk=tof(np.array(json.load(open('back.json')))+[85,0,0])
def sect(V,F,b0):
    T=V[F]; s=T[...,1]-b0; m=(s.min(1)<0)&(s.max(1)>0); T=T[m]; s=s[m]; segs=[]
    for t,ss in zip(T,s):
        pts=[]
        for i,j in [(0,1),(1,2),(2,0)]:
            if (ss[i]<0)!=(ss[j]<0): u=ss[i]/(ss[i]-ss[j]); p=t[i]+u*(t[j]-t[i]); pts.append([p[0],p[2]])
        if len(pts)==2: segs.append(pts)
    return segs
B0=[-21,-19,-17,-15,-13,-11,-10,-8,-7]
fig,ax=plt.subplots(3,3,figsize=(18,18))
for k,b0 in enumerate(B0):
    x=ax.flat[k]
    x.add_collection(LineCollection(sect(VO,FO,b0),colors='k',linewidths=1.2))
    x.add_collection(LineCollection(sect(VH,FH,b0),colors='orange',linewidths=0.8))
    for P,col in [(fr,'r'),(bk,'c')]:
        m=np.abs(P[:,1]-b0)<1.0; x.plot(P[m,0],P[m,2],'o',color=col,ms=5)
    x.set_xlim(-12,22); x.set_ylim(-22,14); x.set_aspect('equal'); x.grid(alpha=.3); x.set_title(f'b={b0} (a horiz: + front, h up: + out)')
plt.savefig('secb.png',dpi=55)
