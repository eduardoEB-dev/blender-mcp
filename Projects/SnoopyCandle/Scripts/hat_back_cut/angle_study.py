import numpy as np
from scipy.spatial import ConvexHull
from sec import M,sec
hv,ht=M["Hat"]; c=np.array([454.31,2.69]); R=53.013
p=hv[ht]; cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(cr,axis=1)/2; un=cr/np.maximum(2*ar,1e-12)[:,None]; ce=p.mean(1)
vol=np.einsum('ij,ij->i',p[:,0],cr)/6; com=(vol[:,None]*p.sum(1)/4).sum(0)/vol.sum(); print("hat vol",vol.sum().round(),"com",com.round(1))
def ov(N,o,lab):
    s=un@N; hgt=o-ce@N; k=hgt>.15; print(lab,"overhang mm2: <30deg from flat",ar[k&(s>np.cos(np.radians(30)))].sum().round(),"| 30-44",ar[k&(s<=np.cos(np.radians(30)))&(s>np.cos(np.radians(44)))].sum().round(),"height",(o-(hv@N).min()).round(1))
    q=k&(s>np.cos(np.radians(30))); return q
n0=np.array([.0492,.0007,-.9988]); q=ov(n0,(hv@n0).max(),"NOW  ")
for back in(123.5,):
  for phi in(40,45,50,55):
    for t in(3,4,5):
      b=np.array([np.cos(np.radians(back)),np.sin(np.radians(back)),0]); s,co=np.sin(np.radians(phi)),np.cos(np.radians(phi)); N=b*s+np.array([0,0,-co]); o=(c@b[:2]+R)*s-285.6*co+t
      e=np.array([-b[1],b[0],0]); g=np.cross(N,e); S=sec(hv,ht,N*o,N).reshape(-1,3); a,h=S@e,S@g; H=ConvexHull(np.c_[a,h]); x=com-0; 
      in_=(H.equations[:,:2]@np.array([x@e,x@g])+H.equations[:,2]).max()
      ov(N,o,f"{back} phi{phi} t{t} face hull {H.volume:.0f} mm2 {np.ptp(a):.0f}x{np.ptp(h):.0f} zrange {S[:,2].min():.1f}-{S[:,2].max():.1f} COM-inside {-in_:.1f} |")
