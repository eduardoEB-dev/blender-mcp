from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import json
root=Path(__file__).resolve().parents[1]
data=np.load(root/'scratch/source.npz')
p=np.load(root/'scratch/profiles.npz')
v=data['v']*100
f=data['f']
c,axes,ts,angles=[p[k] for k in ('c','axes','ts','angles')]
profiles=p['profiles']
refs=p['refs']
# Seek the first rise in radial slope near the segmentation seed.
smoothed=gaussian_filter1d(np.where(np.isfinite(profiles),profiles,np.nan),1.1,axis=1)
turn=np.gradient(np.arctan(np.gradient(smoothed,ts,axis=1)),ts,axis=1)
distance=abs(ts[None,:]-refs[:,1,None])
score=np.where((distance<.85)&np.isfinite(turn),turn-1.8*distance,-np.inf)
seam_t=gaussian_filter1d(ts[score.argmax(axis=1)],1.2,mode='wrap')
q=(v-c)@axes.T
phi=np.mod(np.arctan2(q[:,1],q[:,0]),2*np.pi)
plane=q[:,2]-np.interp(phi,angles,seam_t,period=2*np.pi)
# The insertion direction increases X and Z, maintaining the ROI halfspaces.
r=np.linalg.norm(q[:,:2],axis=1)
profile_r=np.array([np.interp(t,ts,row) for t,row in zip(seam_t,profiles)])
limit=np.interp(phi,angles,profile_r,period=2*np.pi)+1.0+4*np.maximum(plane,0)
plane=np.minimum.reduce([plane,limit-r,v[:,0]-19,v[:,2]-79])
positive=plane>0
adj=f[:,[0,1,1,2,2,0]].reshape(-1,2)
adj=adj[positive[adj].all(1)]
graph=coo_matrix((np.ones(len(adj)),(adj[:,0],adj[:,1])),shape=(len(v),len(v))).tocsr()
_,components=connected_components(graph,directed=False)
tip=int(np.argmax(np.where(positive,v[:,0],-np.inf)))
plane[positive & (components!=components[tip])]*=-1
above=plane[f]>0
ear=f[above.all(1)].tolist()
head=f[~above.any(1)].tolist()
crossing=f[above.any(1)&~above.all(1)]
vertices=v.tolist()
cache={}

def intersect(a,b):
    key=tuple(sorted((a,b)))
    if key not in cache:
        u=plane[a]/(plane[a]-plane[b])
        cache[key]=len(vertices)
        vertices.append((v[a]+u*(v[b]-v[a])).tolist())
    return cache[key]
for face in crossing.tolist():

    for positive,target in ((True,ear),(False,head)):
        poly=[]
        for i,a in enumerate(face):
            b=face[(i+1)%3]
            ina=(plane[a]>0)==positive
            inb=(plane[b]>0)==positive
            if ina:
                poly.append(a)
            if ina!=inb:
                idx=intersect(a,b)
                poly.append(idx)

        for i in range(1,len(poly)-1):
            target.append([poly[0],poly[i],poly[i+1]])

V=np.array(vertices)
E=np.array(ear); H=np.array(head)
start=len(v)
edges=E[:,[0,1,1,2,2,0]].reshape(-1,2)
edges=edges[(edges>=start).all(1)]
a,b=edges.T
links=dict(edges.tolist())
if len(links)!=len(edges) or set(a)!=set(b):
    raise ValueError('Seam is not a collection of oriented rings')
order=[int(a[0])]
while links[order[-1]]!=order[0]:
    order.append(links[order[-1]])
if len(order)!=len(edges):
    remaining=set(links)
    while remaining:
        path=[next(iter(remaining))]
        while links[path[-1]]!=path[0]:
            path.append(links[path[-1]])
        remaining.difference_update(path)
        print('ring',len(path),V[path].min(0),V[path].max(0))
    raise ValueError(f'Multiple rings: first traversed {len(order)} of {len(edges)}')
R=(V[order]-c)@axes.T
delta=np.angle(np.exp(1j*np.diff(np.r_[np.arctan2(R[:,1],R[:,0]),np.arctan2(R[0,1],R[0,0])])))
sv=np.linalg.norm(V[order]-np.roll(V[order],1,axis=0),axis=1)
result=dict(center_mm=c.tolist(),axis_out=axes[2].tolist(),seam_nodes=len(order),
    perimeter_mm=float(sv.sum()),radius_min_max_mm=[float(np.linalg.norm(R[:,:2],axis=1).min()),float(np.linalg.norm(R[:,:2],axis=1).max())],
    angle_reversals=int(min(sum(delta<0),sum(delta>0))),orientation=float(delta.sum()),
    seam_t_range_mm=[float(seam_t.min()),float(seam_t.max())],
    seed_delta_mm=np.quantile(abs(seam_t-refs[:,1]),[.5,.95,1]).tolist(),
    crossings=len(crossing),ear_exterior_faces=len(E),head_exterior_faces=len(H),
    minimum_seam_xz_mm=V[order][:,[0,2]].min(0).tolist())
print(json.dumps(result,indent=2))
(root/'logs/stage_B.json').write_text(json.dumps(result,indent=2))
np.savez_compressed(root/'scratch/shells.npz',v=V,ear=E,head=H,ring=order,c=c,axes=axes,seam_t=seam_t,angles=angles)



