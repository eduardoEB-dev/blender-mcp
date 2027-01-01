import numpy as np,json
from collections import defaultdict
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat'];bd=np.load('bd.npy')
off=np.r_[0,np.cumsum(lens)[:-1]]
E=np.vstack([np.c_[flat[s:s+l],np.roll(flat[s:s+l],-1)] for s,l in zip(off,lens)])
bset=set(map(tuple,bd))
de=[(u,v) for u,v in E if (min(u,v),max(u,v)) in bset]
# restrict to region
de=[(u,v) for u,v in de if 360<W[u,0]<435 and -15<W[u,1]<40 and 85<W[u,2]<105]
out=defaultdict(list)
for u,v in de: out[u].append(v)
print('directed',len(de),'multi-out',[(u,W[u].round(1),len(out[u])) for u in out if len(out[u])>1])
# walk cycles
used=set();cycles=[]
for s in list(out):
    for v0 in out[s]:
        if (s,v0) in used: continue
        cyc=[s];u=s;v=v0
        while (u,v) not in used:
            used.add((u,v));cyc.append(v);u=v
            nxt=[w for w in out[u] if (u,w) not in used]
            if not nxt: break
            v=nxt[0]
        cycles.append(cyc)
cycles.sort(key=len,reverse=True)
print([(len(c),c[0]==c[-1]) for c in cycles[:10]])
np.save('cyc.npy',np.array(cycles[0]))
