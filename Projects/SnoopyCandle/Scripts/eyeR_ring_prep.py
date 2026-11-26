import numpy as np
from scipy.interpolate import RBFInterpolator
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
d=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
b=np.load(S+r"\domebuild_R3.npz"); ring=b['ring']
X=np.load(S+r"\rimC.npy")-O; C=np.c_[X@e1,X@e2,X@n]; K=np.load(S+r"\dome_R.npz")['K']
K2=np.vstack([K,C[::max(1,len(C)//300)]]); rbf=RBFInterpolator(K2[:,:2],K2[:,2],kernel='thin_plate_spline',smoothing=1.0)
R=0.6; ds=np.array([0,0.1,0.2,0.3,0.4,0.48,0.55])
t=np.roll(ring,-1,0)-np.roll(ring,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; nrm=np.c_[-t[:,1],t[:,0]]
if not Path(ring).contains_points(ring[:5]+nrm[:5]*0.2).all(): nrm=-nrm
# smooth normals a bit
for _ in range(3): nrm=(np.roll(nrm,1,0)+2*nrm+np.roll(nrm,-1,0)); nrm/=np.linalg.norm(nrm,axis=1)[:,None]
UV=ring[None]+ds[:,None,None]*nrm[None]           # rows x N x 2
D=rbf(UV.reshape(-1,2)).reshape(UV.shape[:2])
top=D+np.sqrt(R*R-ds**2)[:,None]; bot=D+0.15
W=lambda uv,w: O+uv[...,0,None]*e1+uv[...,1,None]*e2+w[...,None]*n
np.savez(S+r"\ringbuild.npz",top=W(UV,top),bot=W(UV,bot))
print(UV.shape, 'top-bot min %.2f'%(top-bot).min())
