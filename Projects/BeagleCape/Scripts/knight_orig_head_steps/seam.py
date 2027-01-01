import numpy as np, json, sys, scipy.sparse as sp, collections
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
S=sys.argv[1]; d=np.load(S+'/orig.npz'); V,F=d['v'],d['t']
p2=np.array(json.load(open(S+'/picks2.json')))
# NN chain order
rem=[]
while False:
    k=min(rem,key=lambda j:np.linalg.norm(p2[j]-p2[cur])); order.append(k); rem.remove(k); cur=k
P=np.array(json.load(open(S+'/picks2o.json')))
gaps=np.linalg.norm(np.diff(P,axis=0),axis=1); print('gaps',gaps.round(1))
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
key=np.sort(E,1); o=np.lexsort((key[:,1],key[:,0])); ks=key[o]; fo=fidx[o]
same=np.all(ks[1:]==ks[:-1],1); ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T.mean(1)
ang=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1)); concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang/np.radians(50),0,1),0)
L=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1); w=L*(1-0.85*cv)+1e-6
n=len(V); G=sp.coo_matrix((w,(ea[:,0],ea[:,1])),shape=(n,n)).tocsr(); G=G.maximum(G.T)
_,snap=cKDTree(V).query(P); path=[snap[0]]
for a,b in zip(snap[:-1],snap[1:]):
    if a==b: continue
    _,pred=dijkstra(G,indices=a,return_predecessors=True,limit=30); seg=[b]
    while seg[-1]!=a: seg.append(pred[seg[-1]])
    path+=seg[::-1][1:]
path=np.array(path); np.save(S+'/hseam.npy',path); print('path',len(path))
# flood faces
ed=set(map(tuple,np.sort(np.c_[path[:-1],path[1:]],1)))
blocked=np.array([tuple(e) in ed for e in ea])
A=sp.coo_matrix((np.ones((~blocked).sum()),(f1[~blocked],f2[~blocked])),shape=(len(F),len(F)))
nc,lab=connected_components(A,directed=False)
tr=cKDTree(fc)
seeds={'muzzle':(232,-20,118),'red':tuple(json.load(open(S+'/picks1.json'))[12]),'face_top':(205,-15,140)}
for k,s in seeds.items():
    f=tr.query(s)[1]; print(k,lab[f],(lab==lab[f]).sum())
print('components',nc, sorted(collections.Counter(lab).values())[-5:])
np.save(S+'/flab.npy',lab)
