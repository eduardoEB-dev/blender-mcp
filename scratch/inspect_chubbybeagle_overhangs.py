from pathlib import Path
import contextlib,io,numpy as np,json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
code=Path('Projects/SnoopyCandle/Scripts/build_chubbybeagle_print.py').read_text();s={}
with contextlib.redirect_stdout(io.StringIO()):exec(code[:code.index('# Five PLA Basic')],s)
for oid in [7,11,13]:
 o=next(o for o in s['objects'] if o['id']==oid);name=o['names'][0];data=s['meshes'][name];v=(data['v']-o['center'])@o['R'].T;v[:,2]-=o['lo'][2];t=data['t'];q=v[t];cr=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ar=np.linalg.norm(cr,axis=1)*.5;nz=cr[:,2]/np.maximum(2*ar,1e-20);ix=np.where((nz<-np.cos(np.pi/6))&(q[:,:,2].min(1)>.03)&(ar>.0001))[0];tt=t[ix];nf=len(tt);rows=np.repeat(np.arange(nf),3);cols=tt.ravel()+nf;adj=coo_matrix((np.ones(len(rows)*2),(np.r_[rows,cols],np.r_[cols,rows])),shape=(nf+len(v),nf+len(v))).tocsr();_,labels=connected_components(adj);labels=labels[:nf];groups=[]
 for g in np.unique(labels):
  faces=ix[labels==g];pts=q[faces].reshape(-1,3);area=float(ar[faces].sum())
  if area<.5:continue
  groups.append(dict(area_mm2=round(area,2),z_range_mm=np.round([pts[:,2].min(),pts[:,2].max()],3).tolist(),bbox_mm=np.ptp(pts,0).round(3).tolist(),center_mm=pts.mean(0).round(3).tolist()))
 print(name,sorted(groups,key=lambda r:-r['area_mm2'])[:16])
