import numpy as np,json
from scipy.spatial.transform import Rotation
D=np.load('scratch/eye_contour_surface.npz');s=D['samples'];n=D['n'];p=s[:,:3];center=p.mean(0);u=np.cross([0,0,1],n);u/=np.linalg.norm(u);v=np.cross(n,u);A=np.c_[np.ones(len(p)),(p-center)@u,(p-center)@v];c=np.linalg.lstsq(A,s[:,3],rcond=None)[0];nt=n-c[1]*u-c[2]*v;nt/=np.linalg.norm(nt)
axis=np.cross(n,nt);angle=np.arctan2(np.linalg.norm(axis),n@nt);R=Rotation.from_rotvec(axis/np.linalg.norm(axis)*angle).as_matrix()
hit=p+s[:,3,None]*n;surface_center=center+c[0]*n;gap=(hit-surface_center)@nt;target=surface_center+.2*nt
T=np.eye(4);T[:3,:3]=R;T[:3,3]=target-R@center
S=np.eye(4);S[0,0]=-1;S[0,3]=2*242.8679428100586
np.savez('scratch/eye_pose_target.npz',L=T,R=S@T@S,n=nt,center=center,target=target)
print(json.dumps({'rotation_deg':float(np.degrees(angle)),'eye_back_center_shift_mm':(target-center).tolist(),'eye_back_maximum_embed_mm':.25,'offset_length_mm':float(np.linalg.norm(target-center))}))

