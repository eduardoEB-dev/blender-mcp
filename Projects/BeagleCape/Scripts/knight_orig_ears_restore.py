import numpy as np, bmesh, bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from collections import defaultdict, Counter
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
comp=set(np.load(S+"/comp.npy").tolist())
keep=[f for i,f in enumerate(Pc) if i not in comp]
# boundary edges of the hole, as pristine vertex pairs
cnt=Counter()
for f in keep:
    for a,b in zip(f,f[1:]+f[:1]): cnt[(min(a,b),max(a,b))]+=1
hole=[e for e,c in cnt.items() if c==1]
print("hole edges",len(hole),"unmapped",sum(1 for a,b in hole if c2p[a]<0 or c2p[b]<0))
holeP={frozenset((int(c2p[a]),int(c2p[b]))) for a,b in hole}
have={frozenset(c2p[f].tolist()) for f in keep if (c2p[f]>=0).all()}
EP=defaultdict(list)
for i,f in enumerate(Pp):
    for a,b in zip(f,f[1:]+f[:1]): EP[frozenset((a,b))].append(i)
# seed: pristine faces on hole edges that are missing; flood across pristine edges not on hole boundary
seed=set()
for e in holeP:
    for i in EP[e]:
        if frozenset(Pp[i]) not in have: seed.add(i)
add=set(seed); st=list(seed)
while st:
    i=st.pop(); f=Pp[i]
    for a,b in zip(f,f[1:]+f[:1]):
        e=frozenset((a,b))
        if e in holeP: continue
        for j in EP[e]:
            if j not in add and frozenset(Pp[j]) not in have: add.add(j); st.append(j)
q=np.array([Vp[Pp[i]].mean(0) for i in add])
print("add",len(add),"bbox",q.min(0).round(1),q.max(0).round(1))
p2c={}
for f in keep:
    for v in f:
        if c2p[v]>=0: p2c.setdefault(int(c2p[v]),v)
# boundary verts: prefer the current vertex on the hole edge
for a,b in hole:
    p2c[int(c2p[a])]=a; p2c[int(c2p[b])]=b
V=[tuple(v) for v in Vc]; F=[list(f) for f in keep]; newv={}
for i in add:
    qf=[]
    for v in Pp[i]:
        if v in p2c: qf.append(p2c[v])
        else:
            if v not in newv: newv[v]=len(V); V.append(tuple(Vp[v]))
            qf.append(newv[v])
    F.append(qf)
usedv=sorted(set(v for f in F for v in f)); rm={o:n for n,o in enumerate(usedv)}
V=[V[i] for i in usedv]; F=[[rm[v] for v in f] for f in F]
me=bpy.data.meshes.new("r"); me.from_pydata(V,[],F); me.update()
bm=bmesh.new(); bm.from_mesh(me)
bad=[e for e in bm.edges if not e.is_manifold]
print("RESULT verts",len(bm.verts),"faces",len(bm.faces),"bad",len(bad),"vol",round(bm.calc_volume(signed=True),1),"new verts",len(newv))
print("bad by nfaces",Counter(len(e.link_faces) for e in bad))
for e in bad[:6]: print(" bad",len(e.link_faces),tuple(round(c,2) for c in e.verts[0].co))
L=[];St=[];T=[]
for f in F: St.append(len(L)); T.append(len(f)); L+=f
np.savez(S+"/restored.npz",V=np.array(V),L=np.array(L),S=np.array(St),T=np.array(T))
