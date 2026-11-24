import numpy as np,json
from scipy.ndimage import maximum_filter,gaussian_filter,distance_transform_edt,map_coordinates
from pathlib import Path
s=np.load('scratch/hat_strip_source.npz');v=s['v'];C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
NA=720;NZ=141;Z0=280;DZ=.25
fa=(th+180)/.5;fz=(z-Z0)/DZ;ia=np.floor(fa).astype(int)%NA;iz=np.clip(np.floor(fz).astype(int),0,NZ-1)
RM=np.full((NA,NZ),-1.);np.maximum.at(RM,(ia,iz),r);RM=maximum_filter(RM,(3,3),mode=('wrap','nearest'))
outer=(r>57)&(r>RM[ia,iz]-.8)&(z>280)&(z<315)
S=np.zeros((NA,NZ));N=np.zeros_like(S);np.add.at(S,(ia[outer],iz[outer]),r[outer]);np.add.at(N,(ia[outer],iz[outer]),1)
# One continuous radius field, smoothed across the entire cuff arc.
A=gaussian_filter(S,(12,5),mode=('wrap','nearest'));B=gaussian_filter(N,(12,5),mode=('wrap','nearest'));R=A/np.maximum(B,1e-10)
rs=map_coordinates(np.tile(R,(3,1)),np.array([fa+720-.5,np.clip(fz-.5,0,NZ-1)]),order=1,mode='nearest')
a=(th-15)%360
w=np.clip(a/5,0,1)*np.clip((230-a)/5,0,1)
w*=np.clip((z-283)/5,0,1)*np.clip((308-z)/2,0,1)
w=w*w*(3-2*w);w*=np.clip((r-55)/2,0,1)
keydist=np.minimum(np.abs((th-70+180)%360-180),np.abs((th+170+180)%360-180))
w*=~((keydist<4.5)&(z<292))
# Do not affect inner walls or protected geometry below this strip.
dr=np.clip(rs-r,-3.5,3.5)*w
v2=v.copy();v2[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_strip_target.npy',v2)
report={'moved_vertices':int((np.abs(dr)>1e-6).sum()),'max_inward_mm':float(-dr.min()),'max_outward_mm':float(dr.max()),'p95_move_mm':float(np.percentile(np.abs(dr[w>0]),95))}
Path('scratch/hat_strip_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
