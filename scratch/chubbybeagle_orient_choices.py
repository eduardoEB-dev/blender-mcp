import numpy as np,json
from pathlib import Path
W=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work')
def down(n):
 n=np.array(n,float);n/=np.linalg.norm(n);d=np.array([0.,0,-1]);axis=np.cross(n,d);s=np.linalg.norm(axis);c=n@d
 if s<.0001:return np.eye(3) if c>0 else np.diag([1.,-1,-1])
 k=axis/s;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
 return np.eye(3)+s*K+(1-c)*K@K
for name,ns in {'Hat':[(0,0,-1),(0,0,1)],'HatCuff':[(0,0,-1),(0,0,1),(0,1,0)],'HatBrim':[(0,0,-1),(.1215,-.0584,.9909),(0,0,1)],'PlushTongue':[(0,1,.5),(0,1,0),(0,0,1),(0,0,-1)]}.items():
 a=np.load(W/(name+'.npz'));v=a['v'];t=a['t'];tri=v[t].astype(float);cr=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);ar=np.linalg.norm(cr,axis=1)*.5;n=cr/np.maximum(2*ar[:,None],1e-15)
 for normal in ns:
  R=down(normal);vv=v@R.T;qq=vv[t];nz=(n@R.T)[:,2];zmin=vv[:,2].min();onbed=(qq[:,:,2].max(1)<zmin+.05)&(nz<-.985);over=(nz<-np.cos(np.pi/4))&(qq[:,:,2].min(1)>zmin+.3)
  print(name,normal,'dims',np.ptp(vv,0).round(1),'contact',round(ar[onbed].sum(),1),'overhang45',round(ar[over].sum(),1))
