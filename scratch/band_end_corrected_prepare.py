import numpy as np,json
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,distance_transform_edt
from pathlib import Path
s=np.load('scratch/band_end_source.npz');v=s['v'];cur=s['current'];old=s['prior_band'];C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
def fill(a):
 ok=np.isfinite(a);_,ix=distance_transform_edt(~ok,return_indices=True);return a[tuple(ix)]
cur=fill(cur);old=fill(old)
base=gaussian_filter(cur,(1.,8.))
original=gaussian_filter(old,(1.,.6));relief=original-gaussian_filter(original,(0.,8.))
# Carry the established band section out to each front-side crease.
source_th=np.where(th>0,np.minimum(th,16),np.maximum(th,-116))
idx=np.array([np.clip((th+130)/.5,0,320),np.clip((z-266)/.25,0,112)])
sidx=np.array([np.clip((source_th+130)/.5,0,320),idx[1]])
target=map_coordinates(base,idx,order=1,mode='nearest')+map_coordinates(relief,sidx,order=1,mode='nearest')
right=np.clip((th-5)/5,0,1)*np.clip((17.62-th)/.8,0,1)
left=np.clip((-106-th)/5,0,1)*np.clip((th+118.62)/.8,0,1)
w=np.maximum(right,left)*np.clip((z-273)/3,0,1)*np.clip((294-z)/3,0,1)*np.clip((r-55)/2,0,1);w=w*w*(3-2*w)
dr=(target-r)*w*.98
out=v.copy();out[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/band_end_corrected_target.npy',out)
report={'affected_vertices':int((np.abs(dr)>1e-6).sum()),'max_inward_mm':float(-dr.min()),'max_outward_mm':float(dr.max()),'source':'existing original-shaped front band section, continued to creases','stop_angles_deg':[-118.62,17.62],'cuff_changed':False}
Path('scratch/band_end_corrected_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
