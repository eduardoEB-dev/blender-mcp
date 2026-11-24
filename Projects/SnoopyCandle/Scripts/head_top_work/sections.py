import numpy as np, sys
from shapely.geometry import Polygon
from collections import defaultdict
d=np.load('dog.npz'); v=d['v']; f=d['f']
def loops(z):
    s=v[:,2]-z; s[s==0]=1e-9
    fs=s[f]; m=(fs.min(1)<0)&(fs.max(1)>0); F=f[m]
    adj=defaultdict(list)
    for tri in F:
        ks=[]
        for i in range(3):
            a,b=tri[i],tri[(i+1)%3]
            if (s[a]<0)!=(s[b]<0): ks.append((min(a,b),max(a,b)))
        if len(ks)==2: adj[ks[0]].append(ks[1]); adj[ks[1]].append(ks[0])
    def P(k):
        a,b=k; u=s[a]/(s[a]-s[b]); return v[a]+u*(v[b]-v[a])
    seen=set(); out=[]
    for k0 in adj:
        if k0 in seen: continue
        L=[k0]; seen.add(k0); cur=k0
        while True:
            nx=[n for n in adj[cur] if n not in seen]
            if not nx: break
            cur=nx[0]; seen.add(cur); L.append(cur)
        out.append(np.array([P(k) for k in L]))
    return out
if __name__=='__main__':
    for z in map(float,sys.argv[1:]):
        Ls=sorted(loops(z),key=lambda l:-len(l))
        print(z,[(len(l),round(Polygon(l[:,:2]).area) if len(l)>2 else 0,l[:,0].min().round(1),l[:,0].max().round(1),l[:,1].min().round(1),l[:,1].max().round(1)) for l in Ls[:4]])
