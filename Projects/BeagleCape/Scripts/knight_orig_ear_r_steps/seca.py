import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']
def tof(V): q=V-c; return np.c_[q@a,q@b,q@n]
d=np.load('orig.npz'); VO=tof(d['V']); FO=d['F']
fr=tof(np.array(json.load(open('picks.json')))+[85,0,0]); bk=tof(np.array(json.load(open('back.json')))+[85,0,0])
def sect(V,F,a0):
    T=V[F]; s=T[...,0]-a0; m=(s.min(1)<0)&(s.max(1)>0); T=T[m]; s=s[m]; segs=[]
    for t,ss in zip(T,s):
        pts=[]
        for i,j in [(0,1),(1,2),(2,0)]:
            if (ss[i]<0)!=(ss[j]<0): u=ss[i]/(ss[i]-ss[j]); p=t[i]+u*(t[j]-t[i]); pts.append([p[1],p[2]])
        if len(pts)==2: segs.append(pts)
    return segs
A0=[-6,-2,1,4,7,10,13,15,17]
fig,ax=plt.subplots(3,3,figsize=(18,18))
for k,a0 in enumerate(A0):
    x=ax.flat[k]; x.add_collection(LineCollection(sect(VO,FO,a0),colors='k',linewidths=1.2))
    for P,col in [(fr,'r'),(bk,'c')]:
        m=np.abs(P[:,0]-a0)<1.0; x.plot(P[m,1],P[m,2],'o',color=col,ms=5)
    x.set_xlim(-25,22); x.set_ylim(-16,16); x.set_aspect('equal'); x.grid(alpha=.3); x.set_title(f'a={a0} (b horiz up=+, h vert out=+)')
plt.savefig('seca.png',dpi=55)
