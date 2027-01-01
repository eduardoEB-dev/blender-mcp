import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from collections import defaultdict
S=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/ccab1099-f258-4329-88bc-548c46cce4b6/scratchpad"; TOL=3e-4
def load(f):
    d=np.load(S+"/"+f); L,St,T=d['L'],d['S'],d['T']; return d['V'],[L[s:s+t].tolist() for s,t in zip(St,T)]
Vc,Pc=load("cur.npz"); Vp,Pp=load("pristine.npz")
kd=KDTree(len(Vp))
for i,v in enumerate(Vp): kd.insert(Vector(v),i)
kd.balance()
c2p=np.full(len(Vc),-1)
for i,v in enumerate(Vc):
    co,j,d=kd.find(Vector(v))
    if d<TOL: c2p[i]=j
setP={frozenset(f) for f in Pp}
mis=np.array([not((c2p[f]>=0).all() and frozenset(c2p[f].tolist()) in setP) for f in Pc])
print("mismatch faces total",mis.sum())
C=np.array([Vc[f].mean(0) for f in Pc])
E=defaultdict(list)
for i,f in enumerate(Pc):
    for a,b in zip(f,f[1:]+f[:1]): E[(min(a,b),max(a,b))].append(i)
adj=defaultdict(set)
for fs in E.values():
    for x in fs:
        for y in fs:
            if x!=y: adj[x].add(y)
seed=[i for i in np.where(mis)[0] if 165<C[i][0]<188 and -21<C[i][1]<4 and 95<C[i][2]<134]
comp=set(seed); st=list(seed)
while st:
    x=st.pop()
    for y in adj[x]:
        if mis[y] and y not in comp: comp.add(y); st.append(y)
q=C[list(comp)]
print("GROW comp",len(comp),"bbox",q.min(0).round(1),q.max(0).round(1))
for lo,hi,nm in [((160,-30,80),(195,10,92),"below ear"),((185,-30,85),(220,20,100),"collar"),((190,-20,128),(220,10,146),"eyes"),((228,-35,112),(244,-18,128),"nose")]:
    m=((q>=lo)&(q<=hi)).all(1).sum(); print("GROW in",nm,m)
np.save(S+"/comp.npy",np.array(sorted(comp)))
