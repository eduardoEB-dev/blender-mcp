import numpy as np,json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
d=np.load('shell.npz');W=d['W'];bd=np.load('bd_all.npy');n=len(W)
A,B=[np.array(x) for x in json.load(open('picks.json'))];A=A[1:]
L=np.linalg.norm(W[bd[:,0]]-W[bd[:,1]],axis=1)
G=coo_matrix((L,(bd[:,0],bd[:,1])),shape=(n,n)).tocsr();G=G+G.T
bv=np.unique(bd);kb=cKDTree(W[bv])
kd=cKDTree(W)
ia=kd.query(A)[1]; ia=[i for i in ia if i in set(bv)]
# order A along boundary: start at left end (383.7,-5.1), greedy by boundary-geodesic
def path(s,t,G):
    D,P=dijkstra(G,indices=s,return_predecessors=True)
    p=[t]
    while p[-1]!=s: p.append(P[p[-1]]); assert p[-1]>=0
    return p[::-1],D[t]
start=kd.query([383.69873046875, -5.059525489807129, 93.88072204589844])[1]
end=kd.query([419.0067443847656,-3.1466457843780518,99.82137298583984])[1]
# order A picks by geodesic distance from start
Dst=dijkstra(G,indices=start)
ordA=sorted(set(ia),key=lambda i:Dst[i]);print('A geod',[round(Dst[i],1) for i in ordA][-5:])
inner=[start]
for t in ordA[1:]:
    p,_=path(inner[-1],t,G);inner+=p[1:]
print('inner verts',len(inner),'len',sum(np.linalg.norm(np.diff(W[inner],axis=0),axis=1)).round(1),'end',W[inner[-1]].round(1))
# outer: from inner end to inner start via B-near boundary verts, avoiding inner verts
G2=G.tolil()
for i in inner[1:-1]: G2[i,:]=0;G2[:,i]=0
G2=G2.tocsr()
ib=bv[kb.query(B)[1]]
# order B: from right end (425,23) to left (367,-6) -> by geodesic from inner end
De=dijkstra(G2,indices=inner[-1])
ordB=sorted(set(ib),key=lambda i:De[i]);print('B geod',[round(De[i],1) for i in ordB])
outer=[inner[-1]]
for t in ordB+[start]:
    p,_=path(outer[-1],t,G2);outer+=p[1:]
loop=inner+outer[1:-1]
print('outer verts',len(outer),'loop',len(loop),'unique',len(set(loop)))
np.save('loop.npy',np.array(loop));np.save('ninner.npy',len(inner))
