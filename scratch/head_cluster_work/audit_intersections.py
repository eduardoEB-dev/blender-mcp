import numpy as np,json
from pathlib import Path
W=Path('scratch/head_cluster_work');s=np.load(W/'audit_source.npz');w=s['w'];t=s['tri'];p=np.load(W/'head_nonadjacent_intersections.npy');main=int(s['main']);comp=s['component'];poly=s['polygon'];cross=np.cross(w[t[:,1]]-w[t[:,0]],w[t[:,2]]-w[t[:,0]]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/np.maximum(2*area[:,None],1e-30);samepoly=poly[p[:,0]]==poly[p[:,1]];bothmain=(comp[t[p[:,0],0]]==main)&(comp[t[p[:,1],0]]==main);tiny=(area[p[:,0]]<1e-5)|(area[p[:,1]]<1e-5);cent=w[t].mean(1);separation=np.linalg.norm(cent[p[:,0]]-cent[p[:,1]],axis=1)
print('overlaps',len(p),'same polygon',sum(samepoly),'both main',sum(bothmain),'tiny face pairs',sum(tiny),'tri areas percentiles',np.percentile(area[p].ravel(),[0,25,50,75,95,100]))
print('overlap centroid bounds',cent[np.unique(p)].min(0),cent[np.unique(p)].max(0))
valid=bothmain&~samepoly&~tiny;pp=p[valid];print('filtered main nonadjacent',len(pp))
# Connected spatial groups of intersecting triangles.
from scipy.spatial import cKDTree
ids=np.unique(pp);pos=cent[ids];pairs=cKDTree(pos).query_pairs(2.5);parent=np.arange(len(ids))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for a,b in pairs:
 a=root(a);b=root(b)
 if a!=b:parent[a]=b
groups={}
for i in range(len(ids)):groups.setdefault(root(i),[]).append(int(ids[i]))
r=[]
for ix in groups.values():
 pts=cent[ix];r.append({'triangles':len(ix),'center':pts.mean(0).tolist(),'bounds':[pts.min(0).tolist(),pts.max(0).tolist()],'total_area_mm2':float(sum(area[ix])),'ids':ix})
r.sort(key=lambda x:x['triangles'],reverse=True)
for i,g in enumerate(r[:20]):print(i,'triangles',g['triangles'],'area',round(g['total_area_mm2'],3),'center',np.round(g['center'],2).tolist(),'bounds',np.round(g['bounds'],2).tolist())
json.dump(r,open(W/'intersection_clusters.json','w'),indent=2)
