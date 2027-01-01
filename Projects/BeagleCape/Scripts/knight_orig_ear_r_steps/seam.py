import numpy as np, scipy.sparse as sp, collections
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
d=np.load('orig.npz'); V,F=d['V'],d['F']
P=np.load('cross_pts.npy')
# order crossing points: build knn chain graph and take longest cycle via MST-ish walk
t=cKDTree(P)
# greedy nearest-neighbor ordering with 2-opt-free approach: graph of edges <0.8mm, components
pairs=t.query_pairs(0.8,output_type='ndarray')
G=sp.coo_matrix((np.ones(len(pairs)),(pairs[:,0],pairs[:,1])),shape=(len(P),len(P)))
nc,lab=connected_components(G,directed=False); cnt=np.bincount(lab)
print('crossing components',nc,'sizes',sorted(cnt)[::-1][:6])
main=lab==np.argmax(cnt); Q=P[main]
# order by angle around centroid in ear plane
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
q=Q-c; ang=np.arctan2(q@b,q@a); o=np.argsort(ang); Q=Q[o]
# resample every 1.5mm
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Q,Q[:1]],axis=0),axis=1))]
print('loop length',L[-1].round(1))
way=Q[np.searchsorted(L[:-1],np.arange(0,L[-1],1.5)).clip(0,len(Q)-1)]
# Original edge graph, concavity weights
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
T_=V[F]; fn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T_.mean(1)
key=np.sort(E,1); order=np.lexsort((key[:,1],key[:,0])); ks=key[order]; fo=fidx[order]
same=np.all(ks[1:]==ks[:-1],1); ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
ang_=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1)); concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang_/np.radians(40),0,1),0)
Le=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1); w=Le*(1-0.85*cv)+1e-6
n_=len(V); Gw=sp.coo_matrix((w,(ea[:,0],ea[:,1])),shape=(n_,n_)).tocsr(); Gw=Gw.maximum(Gw.T)
_,snap=cKDTree(V).query(way)
s=[snap[0]]
for x in snap[1:]:
    if x!=s[-1]: s.append(x)
if s[-1]==s[0]: s=s[:-1]
path=[]
for u,v in zip(s,s[1:]+s[:1]):
    dd,pred=dijkstra(Gw,indices=u,return_predecessors=True,limit=10)
    seg=[v]
    while seg[-1]!=u: seg.append(pred[seg[-1]]); assert seg[-1]>=0
    path+=seg[::-1][:-1]
# remove spurs a,b,a
ch=True
while ch:
    ch=False
    for i in range(len(path)):
        if path[i-2]==path[i]:
            j=i-1; del path[j]; del path[j if j<len(path) else 0]; ch=True; break
cnt=collections.Counter(path); rep=[k for k,v in cnt.items() if v>1]
print('seam verts',len(path),'repeats',len(rep))
np.save('seamR.npy',np.array(path))
dev,_=cKDTree(Q).query(V[path]); print('seam dev from boolean crossing: median %.2f max %.2f'%(np.median(dev),dev.max()))
