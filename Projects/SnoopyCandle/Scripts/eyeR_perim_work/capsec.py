# Build closed local section of f4 around EyeR: local faces + fan cap to apex behind the eye. Checks cap clearance from cutter.
from sbuild import *
D=load_parts(); c0,ax,b1,b2,R=frame()
V,PL=load_state(SD+'f4.npz'); RL=26.0
loc=np.array([np.linalg.norm(V[f]-c0,axis=1).max()<RL for f in PL])
vf=defaultdict(list)
near=np.linalg.norm(V-c0,axis=1)<RL+10
for i,f in enumerate(PL):
    if near[f].any():
        for x in f: vf[int(x)].append(i)
for it in range(20):
    LF=[PL[i] for i in np.nonzero(loc)[0]]
    cnt=defaultdict(int)
    for f in LF:
        for k in range(len(f)): a,b=int(f[k]),int(f[(k+1)%len(f)]); cnt[(min(a,b),max(a,b))]+=1
    bv=defaultdict(int)
    for (a,b),c in cnt.items():
        if c==1: bv[a]+=1; bv[b]+=1
    # find loops; grow local set at verts of small loops or pinches
    be=[(a,b) for (a,b),c in cnt.items() if c==1]; adj=defaultdict(list)
    for a,b in be: adj[a].append(b); adj[b].append(a)
    seen=set(); comps=[]
    for v in adj:
        if v in seen: continue
        q=[v]; seen.add(v); comp=[v]
        while q:
            x=q.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); q.append(y); comp.append(y)
        comps.append(comp)
    pin=[v for v,c in bv.items() if c>2]
    small=[c for c in comps if len(c)<100]
    if not small and not pin: break
    add=set(j for c in small for v in c for j in vf[v])|set(j for v in pin for j in vf[v])
    loc[list(add)]=True
LF=[PL[i] for i in np.nonzero(loc)[0]]
cnt=defaultdict(int); dire={}
for f in LF:
    for k in range(len(f)):
        a,b=int(f[k]),int(f[(k+1)%len(f)]); key=(min(a,b),max(a,b)); cnt[key]+=1; dire[key]=(a,b)
be=[dire[k] for k,c in cnt.items() if c==1]; nxt={}
for a,b in be: assert a not in nxt; nxt[a]=b
loops=[]; used=set()
for a,_ in be:
    if a in used: continue
    Lp=[a]; used.add(a); c=nxt[a]
    while c!=a: Lp.append(c); used.add(c); c=nxt[c]
    loops.append(Lp)
print('local faces',len(LF),'boundary loops',[len(l) for l in loops])
apex=c0-ax*70.
cap=[]
for lp in loops:
    for k in range(len(lp)): cap.append((lp[(k+1)%len(lp)],lp[k],-1))   # reversed edge direction -> consistent winding
# cutter clearance: min distance of cutter verts to cap triangles (sampled)
Ev=np.vstack([D['v3'],D['v4']])
P=[]; 
for a,b,_ in cap:
    for s in np.linspace(0,1,9):
        for t in np.linspace(0,1-s,max(2,int(9*(1-s)))): P.append(V[a]*(1-s-t)+V[b]*s+apex*t)
from scipy.spatial import cKDTree
d,_=cKDTree(Ev).query(np.array(P)); print('cap clearance from cutter verts: min %.2f mm'%d.min())
bd,_=cKDTree(Ev).query(V[np.unique(np.concatenate(loops))]); print('stitch boundary clearance from cutter: min %.2f mm'%bd.min())
used=np.unique(np.concatenate(LF)); Vloc=np.vstack([V[used],apex]); rm=-np.ones(len(V)+1,int); rm[used]=np.arange(len(used)); rm[-1]=len(used)
Floc=[rm[np.asarray(f)] for f in LF]+[rm[np.array(c)] for c in cap]
np.savez_compressed(SD+'capsec.npz',V=Vloc,lt=np.array([len(f) for f in Floc]),lv=np.concatenate(Floc),glob=used,nloc=len(LF),loc=loc)
