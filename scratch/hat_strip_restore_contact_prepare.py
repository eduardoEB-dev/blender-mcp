import numpy as np,json
from scipy.ndimage import distance_transform_edt,map_coordinates,gaussian_filter,gaussian_filter1d
from pathlib import Path
s=np.load('scratch/hat_strip_restore_source.npz');v=np.load('scratch/hat_strip_restore_target.npy');C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);a=(np.degrees(np.arctan2(q[:,1],q[:,0]))+180)/.5;z=v[:,2]
R=np.load('scratch/hat_overlap_source.npz')['R'];rp=np.tile(R,(3,1));valid=np.isfinite(rp);dist,ix=distance_transform_edt(~valid,sampling=(.55,.5),return_indices=True);field=gaussian_filter(rp[tuple(ix)],(4,2))
idx=np.array([a+720,np.clip((z-258)/.5,0,100)])
ci=map_coordinates(field,idx,order=1,mode='nearest');dd=map_coordinates(dist,idx,order=1,mode='nearest')
# Preserve the restored source surface above the contact, feather only into it.
w=np.clip(1-dd/1.5,0,1);w=w*w*(3-2*w)
# Only change the upper contact zone; retain the existing lower fit.
cv=s['cv'];ct=(np.degrees(np.arctan2(cv[:,1]-C[1],cv[:,0]-C[0]))+180)/.5;top=np.full(720,-1e6);np.maximum.at(top,np.floor(ct).astype(int)%720,cv[:,2]);present=top>0
_,ii=distance_transform_edt(~np.tile(present,3),return_indices=True);tops=gaussian_filter1d(np.tile(top,3)[ii[0]],4);zt=map_coordinates(tops,np.array([a+720]),order=1,mode='nearest')
band=np.clip((z-(zt-5))/2,0,1);band=band*band*(3-2*band)
angle=(a*.5-180-15)%360
aw=np.clip(angle/5,0,1)*np.clip((230-angle)/5,0,1)
w=np.clip((zt+2-z)/2,0,1);w=w*w*(3-2*w)
w*=aw*band*np.clip((r-55)/2,0,1)
dr=np.maximum(ci+.4-r,0)*w
v2=v.copy();v2[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_strip_restore_contact.npy',v2)
print(json.dumps({'contact_vertices':int((dr>1e-6).sum()),'max_contact_extension_mm':float(dr.max()),'target_radial_overlap_mm':.4}))
