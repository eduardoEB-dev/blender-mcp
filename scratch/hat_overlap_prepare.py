import numpy as np,json
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates,maximum_filter
from pathlib import Path
s=np.load('scratch/hat_overlap_source.npz');v=s['v'];R=s['R'];C=np.array([234.3045,2.6945]);valid=np.isfinite(R)
# Pad angle periodically before filling missing radial samples.
RP=np.tile(R,(3,1));ok=np.isfinite(RP)
dist,ix=distance_transform_edt(~ok,sampling=(.55,.5),return_indices=True)
filled=RP[tuple(ix)];smooth=gaussian_filter(filled,(1.,1.))
filled=filled[720:1440];smooth=smooth[720:1440];dist=dist[720:1440]
res=np.abs(R[valid]-smooth[valid])
q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.arctan2(q[:,1],q[:,0]);ai=(th+np.pi)/(2*np.pi)*720;zi=(v[:,2]-258)/.5
indices=np.array([ai%720,np.clip(zi,0,100)])
target=map_coordinates(filled,indices,order=1,mode='nearest')
edge_dist=map_coordinates(dist,indices,order=1,mode='nearest')
w=np.clip(1-edge_dist/1.5,0,1);w=w*w*(3-2*w)
# Restrict to the outer hat wall and preserve existing key seats.
ha=np.floor(ai).astype(int)%720;hz=np.clip(np.floor(zi).astype(int),0,100)
rm=np.full((720,101),-1.);np.maximum.at(rm,(ha,hz),r);rm=maximum_filter(rm,size=(5,3),mode=('wrap','nearest'))
outer=(r>57)&(r>rm[ha,hz]-1.2)&(v[:,2]>258)&(v[:,2]<308)
deg=np.degrees(th)
ad=lambda a: np.abs((deg-a+180)%360-180)
keys=(np.minimum(ad(70),ad(-170))<4.5)&(v[:,2]<292)
dr=np.clip(target+.4-r,0,3.5)*w*outer*~keys
v2=v.copy();v2[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_overlap_target.npy',v2)
report={'moved_vertices':int((dr>1e-6).sum()),'max_extension_mm':float(dr.max()),'extension_p95_mm':float(np.percentile(dr[dr>1e-6],95)),'nominal_radial_overlap_mm':.4,'cuff_radial_roughness_p50_p95_p99_mm':np.percentile(res,[50,95,99]).tolist(),'key_seats_protected':True}
Path('scratch/hat_overlap_extension_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
