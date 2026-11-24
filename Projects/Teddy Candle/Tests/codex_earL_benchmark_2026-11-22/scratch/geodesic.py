from pathlib import Path
import json
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
root=Path(__file__).resolve().parents[1]
data=np.load(root/'scratch/source.npz')
p=np.load(root/'scratch/profiles.npz')
V=data['v']*100
F=data['f']
c,axes,ts,angles=[p[k] for k in ('c','axes','ts','angles')]
profiles,refs=p['profiles'],p['refs']
smooth=gaussian_filter1d(np.where(np.isfinite(profiles),profiles,np.nan),1.1,axis=1)
turn=np.gradient(np.arctan(np.gradient(smooth,ts,axis=1)),ts,axis=1)
distance=abs(ts[None,:]-refs[:,1,None])
score=np.where((distance<.70)&np.isfinite(turn),turn-3*distance,-np.inf)
height=gaussian_filter1d(ts[score.argmax(axis=1)],1.65,mode='wrap')
radius=np.array([np.interp(t,ts,row) for t,row in zip(height,profiles)])
radius=gaussian_filter1d(np.clip(radius,refs[:,0]-.55,refs[:,0]+.55),1.2,mode='wrap')
target=np.column_stack([np.cos(angles)*radius,np.sin(angles)*radius,height])@axes+c
source_tree=cKDTree(V)
seeds=source_tree.query(target[::3])[1]
directed=F[:,[0,1,1,2,2,0]].reshape(-1,2)
edges, inv, counts=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
near=cKDTree(target).query(V)[0]
candidate=edges[(near[edges]<1.35).all(1)&(counts==2)]
delta=V[candidate[:,0]]-V[candidate[:,1]]
weights=np.linalg.norm(delta,axis=1)*(1+8*near[candidate].mean(1)**2)
local=np.unique(candidate)
index=np.searchsorted(local,candidate)
graph=coo_matrix((weights,(index[:,0],index[:,1])),shape=(len(local),len(local))).tocsr()
loop=[]
for a,b in zip(seeds,np.roll(seeds,-1)):
    if a==b: continue
    aa,bb=np.searchsorted(local,[a,b])
    _,prev=dijkstra(graph,directed=False,indices=aa,return_predecessors=True)
    route=[bb]
    while route[-1]!=aa:
        pred=prev[route[-1]]
        if pred<0: raise ValueError('Disconnected seam anchors')
        route.append(pred)
    loop.extend(local[route[:0:-1]].tolist())
# Retraced spurs carry zero winding and can be removed by loop erasure.
def erase(path):
    seen={}; output=[]
    for node in path:
        if node in seen:
            for old in output[seen[node]+1:]: del seen[old]
            output=output[:seen[node]+1]
        else:
            seen[node]=len(output); output.append(node)
    return output
# Choose a starting node away from any retraced spur.
from collections import Counter
freq=Counter(loop)
offset=next(i for i,node in enumerate(loop) if freq[node]==1)
loop=erase(loop[offset:]+loop[:offset])
block=np.sort(np.column_stack((loop,np.roll(loop,-1))),axis=1)
base=len(V)
codes=edges[:,0].astype(np.int64)*base+edges[:,1]
barrier=np.searchsorted(codes,block[:,0].astype(np.int64)*base+block[:,1])
ix=np.argsort(inv,kind='stable')
starts=np.cumsum(counts)-counts
good=counts==2
good[barrier]=False
fa=ix[starts[good]]//3
fb=ix[starts[good]+1]//3
adj=coo_matrix((np.ones(len(fa),dtype=bool),(fa,fb)),shape=(len(F),len(F))).tocsr()
_,comp=connected_components(adj,directed=False)
tip=np.argmax(np.where(V[:,2]>83,V[:,0],-np.inf))
piece=comp==comp[np.flatnonzero(np.any(F==tip,axis=1))[0]]
E=F[piece]; H=F[~piece]
seam_ids=set(block[:,0].astype(np.int64)*base+block[:,1])
orient=[]
for a,b in E[:,[0,1,1,2,2,0]].reshape(-1,2):
    if int(min(a,b))*base+int(max(a,b)) in seam_ids: orient.append((int(a),int(b)))
assert len(orient)==len(loop), (len(orient),len(loop))
if (loop[0],loop[1]) not in set(orient): loop=loop[::-1]
R=(V[loop]-c)@axes.T
phi=np.arctan2(R[:,1],R[:,0])
delta=np.angle(np.exp(1j*(np.roll(phi,-1)-phi)))
r=np.linalg.norm(R[:,:2],axis=1)
result=dict(center_mm=c.tolist(),axis_out=axes[2].tolist(),seam_nodes=len(loop),
    perimeter_mm=float(np.linalg.norm(V[loop]-np.roll(V[loop],1,axis=0),axis=1).sum()),
    radius_min_max_mm=[float(r.min()),float(r.max())],angle_reversals=int(min(sum(delta<0),sum(delta>0))),
    radial_winding_deg=float(np.degrees(delta.sum())),ear_exterior_faces=len(E),head_exterior_faces=len(H),
    max_ear_vertex_distance_from_tripo_skin_mm=float(cKDTree(np.load(root/'scratch/seeds.npz')['ear']).query(V[np.unique(E)])[0].max()),
    seam_distance_from_target_mm=np.quantile(near[loop],[.5,.95,1]).tolist(),
    ear_bounds_mm=[V[np.unique(E)].min(0).tolist(),V[np.unique(E)].max(0).tolist()])
print(json.dumps(result,indent=2))
(root/'logs/stage_B.json').write_text(json.dumps(result,indent=2))
np.savez_compressed(root/'scratch/shells.npz',v=V,ear=E,head=H,ring=loop,c=c,axes=axes)


