import numpy as np,json
from pathlib import Path
W=Path('scratch/head_cluster_work')
def metrics(w,t):
 P=w[t];cr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);double=np.linalg.norm(cr,axis=1);normal=cr/np.maximum(double[:,None],1e-30);vn=np.zeros_like(w)
 for j in range(3):np.add.at(vn,t[:,j],cr)
 vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-30);reference=vn[t].sum(1);reference/=np.maximum(np.linalg.norm(reference,axis=1)[:,None],1e-30);angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',normal,reference),-1,1)));den=np.sum((P[:,1]-P[:,0])**2,axis=1)+np.sum((P[:,2]-P[:,1])**2,axis=1)+np.sum((P[:,0]-P[:,2])**2,axis=1);quality=2*np.sqrt(3)*double/np.maximum(den,1e-30);return angle,quality,double/2
old=np.load(W/'source.npz');bt=np.load(W/'before_triangles.npy');ang,q,ar=metrics(old['w'],bt)
for label in json.load(open(W/'config.json')):
 seed=np.load(W/(label+'_seed.npz'))['ids'];mask=np.isin(bt,seed).any(1);print(label,'baseline max angle',ang[mask].max(),'min quality',q[mask].min(),'facets angle>10 low quality<.3',sum(mask&(ang>10)&(q<.3)))
s=np.load(W/'audit_source.npz');w=s['w'];t=s['tri'];angle,quality,area=metrics(w,t);head=w[t].mean(1)[:,2]>160;main=s['component'][t[:,0]]==int(s['main']);flag=head&main&(area>.002)&(((angle>10)&(quality<.3))|(angle>45));ids=np.where(flag)[0];print('suspect surface triangles',len(ids))
# Components of suspect triangles sharing vertices; these are candidates, not automatic repair instructions.
ad={}
for i in ids:
 for v in t[i]:ad.setdefault(int(v),[]).append(int(i))
seen=set();groups=[]
for i in ids:
 if i in seen:continue
 seen.add(i);stack=[int(i)];group=[]
 while stack:
  a=stack.pop();group.append(a)
  for v in t[a]:
   for b in ad[int(v)]:
    if b not in seen:seen.add(b);stack.append(b)
 ix=np.array(group);points=w[t[ix]].reshape(-1,3);cent=w[t[ix]].mean((0,1));groups.append({'triangles':len(ix),'center':cent.tolist(),'bounds':[points.min(0).tolist(),points.max(0).tolist()],'max_angle_deg':float(angle[ix].max()),'area_mm2':float(area[ix].sum()),'ids':group})
groups.sort(key=lambda x:x['area_mm2'],reverse=True);json.dump(groups,open(W/'surface_fold_candidates.json','w'),indent=2);np.savez(W/'surface_metrics.npz',angle=angle,quality=quality,area=area)
for i,g in enumerate(groups[:30]):print(i,g['triangles'],'triangles area',round(g['area_mm2'],2),'angle',round(g['max_angle_deg'],1),'center',np.round(g['center'],2).tolist(),'bounds',np.round(g['bounds'],2).tolist())
