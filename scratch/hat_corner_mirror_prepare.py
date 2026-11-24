import numpy as np,json
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
from pathlib import Path
s=np.load('scratch/hat_corner_mirror_source.npz');v=s['v'];R=s['R'];C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
valid=np.isfinite(R);_,ix=distance_transform_edt(~valid,return_indices=True);field=gaussian_filter(R[tuple(ix)],(1.,.7))
# Reflect the original right-hand corner across the front band's centre plane.
axis=-50.5;left=th<axis;st=np.where(left,2*axis-th,th)
idx=np.array([np.clip((st-8)/.25,0,104),np.clip((z-260)/.25,0,200)])
target=map_coordinates(field,idx,order=1,mode='nearest');has=map_coordinates(valid.astype(float),idx,order=1,mode='nearest')>.999
angular=np.clip((10-np.abs(st-21))/5,0,1)
vertical=np.clip((z-264)/4,0,1)*np.clip((308-z)/4,0,1)
w=angular*vertical*np.clip((r-55)/2,0,1)*has;w=w*w*(3-2*w)
dr=(target-r)*w*.98
out=v.copy();out[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_corner_mirror_target.npy',out)
report={'affected_vertices':int((np.abs(dr)>1e-6).sum()),'right_vertices':int(((np.abs(dr)>1e-6)&~left).sum()),'left_vertices':int(((np.abs(dr)>1e-6)&left).sum()),'max_inward_mm':float(-dr.min()),'max_outward_mm':float(dr.max()),'source':'Original cap right corner; reflected to left about band centre plane','scope':'two band/cuff end junctions only; angular feather 5deg; z264..308'}
Path('scratch/hat_corner_mirror_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
