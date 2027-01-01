import numpy as np, scipy.sparse as sp, collections
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
d=np.load('orig.npz'); V,F=d['V'],d['F']
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
w=np.load('waypts.npz'); front,junc,redtop=w['front'],w['junc'],w['redtop']
front=front[np.argsort(-front[:,1])]; junc=junc[np.argsort(junc[:,1])]; rt=redtop[np.argsort(-redtop[:,1])]
seq=np.r_[rt,front,junc]   # top -> red hidden down -> front crease down -> junction up -> (close to top)
W3=c+seq[:,0:1]*a+seq[:,1:2]*b+seq[:,2:3]*n
# resample ~1mm
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W3,axis=0),axis=1))]
way=np.array([W3[np.searchsorted(L,t).clip(0,len(W3)-1)] for t in np.arange(0,L[-1],1.0)])
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
T_=V[F]; fn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T_.mean(1)
key=np.sort(E,1); order=np.lexsort((key[:,1],key[:,0])); ks=key[order]; fo=fidx[order]
same=np.all(ks[1:]==ks[:-1],1); ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
ang_=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1)); concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang_/np.radians(40),0,1),0)
Le=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1); wt=Le*(1-0.85*cv)+1e-6
nV=len(V); G=sp.coo_matrix((wt,(ea[:,0],ea[:,1])),shape=(nV,nV)).tocsr(); G=G.maximum(G.T)
_,snap=cKDTree(V).query(way)
s=[snap[0]]
for x in snap[1:]:
    if x!=s[-1]: s.append(x)
if s[-1]==s[0]: s=s[:-1]
path=[]; bad=0
for u,v in zip(s,s[1:]+s[:1]):
    dd,pred=dijkstra(G,indices=u,return_predecessors=True,limit=25)
    if pred[v]<0 and u!=v: bad+=1; continue
    seg=[v]
    while seg[-1]!=u: seg.append(pred[seg[-1]])
    path+=seg[::-1][:-1]
print('unreachable legs',bad)
ch=True
while ch:
    ch=False
    for i in range(len(path)):
        if path[i-2]==path[i]:
            j=i-1; del path[j]; del path[j if j<len(path) else 0]; ch=True; break
# cut loops: if a vertex repeats, remove the sub-loop between
ch=True
while ch:
    ch=False; pos={}
    for i,x in enumerate(path):
        if x in pos:
            j=pos[x]
            if i-j < len(path)/2: del path[j:i]
            else: path=path[j:i]
            ch=True; break
        pos[x]=i
P=V[path]; Lp=np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1).sum()
print('seam verts',len(path),'length %.1f'%Lp,'concave edge share',end=' ')
es=set(map(tuple,np.sort(ea[cv>0.3],1)))
print(np.mean([tuple(sorted(e)) in es for e in zip(path,path[1:]+path[:1])]).round(2))
np.save('seamR.npy',np.array(path))
