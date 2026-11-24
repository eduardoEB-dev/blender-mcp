import numpy as np,json
from scipy.ndimage import gaussian_filter1d,gaussian_filter,distance_transform_edt,map_coordinates
from pathlib import Path
s=np.load('scratch/hat_strip_restore_source.npz');v=s['v'];R=s['R'];cv=s['cv'];C=np.array([234.3045,2.6945])
q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
ct=np.degrees(np.arctan2(cv[:,1]-C[1],cv[:,0]-C[0]));ci=np.floor((ct+180)/.5).astype(int)%720
ctop=np.full(720,-1e6);np.maximum.at(ctop,ci,cv[:,2]);present=ctop>0
_,ix=distance_transform_edt(~np.tile(present,3),return_indices=True);full=np.tile(ctop,3)[ix[0]];top=gaussian_filter1d(full,2)[720:1440]
fa=(th+180)/.5;fz=(z-280)/.25
rp=np.tile(R,(3,1));ok=np.isfinite(rp);_,ix=distance_transform_edt(~ok,return_indices=True);filled=rp[tuple(ix)]
# Lightly fair the source profile, retaining the original hat curvature.
field=gaussian_filter(filled,(1.5,1.2))
rs=map_coordinates(field,np.array([fa+720,np.clip(fz,0,120)]),order=1,mode='nearest')
zt=map_coordinates(np.tile(top,3),np.array([fa+720]),order=1,mode='nearest')
a=(th-15)%360;aw=np.clip(a/5,0,1)*np.clip((230-a)/5,0,1)
# Confine restoration to the top edge and the short strip immediately above it.
w=aw*np.clip((z-(zt-5.0))/2.0,0,1)*np.clip((zt+7-z)/2,0,1)*np.clip((r-55)/2,0,1)
w*=((z>280)&(z<310));w=w*w*(3-2*w)
dr=(rs-r)*w*.98
v2=v.copy();v2[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_strip_restore_target.npy',v2)
report={'moved_vertices':int((np.abs(dr)>1e-6).sum()),'max_inward_mm':float(-dr.min()),'max_outward_mm':float(dr.max()),'cuff_top_range':np.percentile(top[present],[0,50,100]).tolist(),'source':'Original 3MF hat object7, lightly faired','scope':'cuff top minus1mm to plus7mm, feathered'}
Path('scratch/hat_strip_restore_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
