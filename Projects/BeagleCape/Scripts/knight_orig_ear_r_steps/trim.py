import numpy as np, collections, sys, os
from scipy.spatial import cKDTree
TRIM=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
d=np.load('orig.npz'); VO=d['V']; path=np.load('seamR.npy'); SP=VO[path]
e=np.load('ear_out.npz'); V,F=e['V'],e['F']; cut=np.load('ear_cutmask.npy')
# dense seam polyline samples
seg=np.r_[SP,SP[:1]]; dense=np.concatenate([np.linspace(seg[i],seg[i+1],6,endpoint=False) for i in range(len(SP))])
dv,_=cKDTree(dense).query(V)
import os
f_=np.load('frame.npz'); c_,a_,b_,n_=f_['c'],f_['a'],f_['b'],f_['n']
w_=np.load('waypts.npz'); J=w_['junc']; J3=c_+J[:,0:1]*a_+J[:,1:2]*b_+J[:,2:3]*n_
Fr=w_['front']; F3=c_+Fr[:,0:1]*a_+Fr[:,1:2]*b_+Fr[:,2:3]*n_
dj,_=cKDTree(J3).query(dense); df,_=cKDTree(F3).query(dense)
isj=(dj<df)&(dj<1.5)
JT=float(os.environ.get('JTRIM','0.6'))
thr=np.where(isj,JT,TRIM)
dv,iv=cKDTree(dense).query(V); tv=thr[iv]
keep=cut&((dv-tv)[F].min(1)>0)
if os.path.exists('excl.npy'):
    X=np.load('excl.npy'); dx,_=cKDTree(X[:,:3]).query(V); keep&=~(dx[F].min(1)<1.0)
Fk=F[keep]
# largest component
E=np.r_[Fk[:,[0,1]],Fk[:,[1,2]],Fk[:,[2,0]]]; fi=np.tile(np.arange(len(Fk)),3)
emap=collections.defaultdict(list)
for k,fx in zip(map(tuple,np.sort(E,1)),fi): emap[k].append(fx)
adj=collections.defaultdict(list)
for k,fs in emap.items():
    for x in fs:
        for y in fs:
            if x!=y: adj[x].append(y)
lab=-np.ones(len(Fk),int); cc=0
for s in range(len(Fk)):
    if lab[s]>=0: continue
    st=[s]; lab[s]=cc
    while st:
        x=st.pop()
        for y in adj[x]:
            if lab[y]<0: lab[y]=cc; st.append(y)
    cc+=1
sz=np.bincount(lab); print('components',cc,'sizes',sorted(sz)[::-1][:5])
Fk=Fk[lab==np.argmax(sz)]
# boundary loops
E=np.r_[Fk[:,[0,1]],Fk[:,[1,2]],Fk[:,[2,0]]]; ks=collections.Counter(map(tuple,np.sort(E,1)))
bd=[k for k,v in ks.items() if v==1]
adj=collections.defaultdict(list)
for u,v in bd: adj[u].append(v); adj[v].append(u)
print('boundary edges',len(bd),'nonmanifold bverts',sum(1 for k,v in adj.items() if len(v)!=2))
seen=set(); loops=[]
for s in adj:
    if s in seen: continue
    l=[s]; seen.add(s); prev=None; cur=s
    while True:
        nx=[x for x in adj[cur] if x!=prev and x not in seen]
        if not nx: break
        prev,cur=cur,nx[0]; l.append(cur); seen.add(cur)
    loops.append(l)
print('boundary loops',[len(l) for l in loops])
np.savez('S_trim.npz',V=V,F=Fk)
