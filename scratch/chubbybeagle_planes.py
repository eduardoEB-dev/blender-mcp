import numpy as np,json
from pathlib import Path
W=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work')
for p in W.glob('*.npz'):
 z=np.load(p);v=z['v'].astype(float);t=z['t'];q=v[t];cr=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(cr,axis=1)*.5;n=cr/np.maximum(2*a[:,None],1e-15);keys=np.c_[np.round(n*100),np.round((n*q[:,0]).sum(1)/.05)];_,ii=np.unique(keys,axis=0,return_inverse=True);ii=ii.ravel();area=np.bincount(ii,a);order=np.argsort(area)[-5:][::-1];out=[]
 for j in order:
  ix=ii==j;normal=(n[ix]*a[ix,None]).sum(0);normal/=np.linalg.norm(normal);dots=v@normal;plane=(q[ix,0]@normal*a[ix]).sum()/a[ix].sum();ext=dots.max()-plane;out.append({'area':round(float(area[j]),1),'n':normal.round(5).tolist(),'outside_plane_mm':round(float(ext),3)})
 print(p.stem,out)
