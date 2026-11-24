import numpy as np,json
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
from pathlib import Path
s=np.load('scratch/hat_front_band_source.npz');v=s['v'];R=s['R'];C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
p=np.tile(R,(3,1));valid=np.isfinite(p);_,ii=distance_transform_edt(~valid,return_indices=True);field=gaussian_filter(p[tuple(ii)],(1.5,.6))
ai=(th+180)/.5;zi=(z-276)/.25;idx=np.array([ai+720,np.clip(zi,0,96)])
rs=map_coordinates(field,idx,order=1,mode='nearest')
aw=np.clip((th+124)/4,0,1)*np.clip((23-th)/4,0,1)
w=aw*np.clip((z-276)/4,0,1)*np.clip((300-z)/5,0,1)*np.clip((r-55)/2,0,1);w=w*w*(3-2*w)
dr=(rs-r)*w*.98;out=v.copy();out[:,:2]+=q/np.maximum(r[:,None],1e-9)*dr[:,None]
np.save('scratch/hat_front_band_target.npy',out)
report={'moved_vertices':int((np.abs(dr)>1e-6).sum()),'max_inward_mm':float(-dr.min()),'max_outward_mm':float(dr.max()),'scope':'front arc -124..23 degrees, z276..300 feathered; original source hat contour'}
Path('scratch/hat_front_band_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
