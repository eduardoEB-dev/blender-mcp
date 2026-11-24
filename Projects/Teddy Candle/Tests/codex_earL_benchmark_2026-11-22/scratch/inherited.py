from pathlib import Path
from collections import Counter
import json
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
root=Path(__file__).resolve().parents[1]
a=np.load(root/'scratch/shells.npz')
v=a['v']; h=a['head']; e=a['ear']
def incidence(f):
    edges,counts=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0,return_counts=True)
    return {tuple(x):int(n) for x,n in zip(edges[counts!=2],counts[counts!=2])}
original=incidence(np.vstack((e,h)))
remaining=incidence(h)
opened=[k for k,n in remaining.items() if n==1 and original.get(k,2)>2]
graph=coo_matrix((np.ones(h.size,dtype=bool),(h[:,[0,1,2]].ravel(),h[:,[1,2,0]].ravel())),shape=(len(v),len(v))).tocsr()
_,label=connected_components(graph,directed=False)
groups,label_counts=np.unique(label[np.unique(h)],return_counts=True)
islands=[]
for g in groups[label_counts==4]:
    ids=np.flatnonzero(label==g)
    ff=h[np.isin(h[:,0],ids)]
    xyz=v[ids]
    islands.append(dict(vertices=ids.tolist(),faces=ff.tolist(),center_mm=xyz.mean(0).tolist(),bbox_mm=np.ptp(xyz,axis=0).tolist()))
result=dict(source_overfull_edges_now_open=len(opened),source_incidence=dict(Counter(original[k] for k in opened)),detached_source_tetrahedra=islands)
(root/'logs/inherited.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))

