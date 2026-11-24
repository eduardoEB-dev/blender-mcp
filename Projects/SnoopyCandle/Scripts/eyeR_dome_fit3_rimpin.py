import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
d=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
X=np.load(S+r"\rimC.npy")-O; C=np.c_[X@e1,X@e2,X@n]
old=np.load(S+r"\dome_R.npz"); K=old['K']; ring=old['ring']
print('ring vs centerline 2D dist p95 %.2f'%np.percentile(cKDTree(C[:,:2]).query(ring)[0],95))
# rim centerline pts (subsample) only inside oval band, exclude where lid crosses (rim w under lid is the lid), use all
Cs=C[::max(1,len(C)//300)]
K2=np.vstack([K,Cs])
rbf=RBFInterpolator(K2[:,:2],K2[:,2],kernel='thin_plate_spline',smoothing=1.0)
r_old=RBFInterpolator(K[:,:2],K[:,2],kernel='thin_plate_spline',smoothing=2.0)
print('resid interior max %.3f  rim max %.3f'%(np.abs(rbf(K[:,:2])-K[:,2]).max(),np.abs(rbf(Cs[:,:2])-Cs[:,2]).max()))
b=np.load(S+r"\domebuild_R.npz"); inner=b['inner']
hr=rbf(ring); hi=rbf(inner)
dd=hi-r_old(inner); dist=cKDTree(ring).query(inner)[0]
for lo,hi_ in [(0,1),(1,2),(2,3),(3,99)]:
    m=(dist>=lo)&(dist<hi_); print('change vs approved dome, %g-%g mm from edge: p50 %.2f min %.2f'%(lo,hi_,np.median(dd[m]),dd[m].min()))
print('new rim h %.2f-%.2f peak %.2f'%(hr.min(),hr.max(),hi.max()))
np.savez(S+r"\domebuild_R2.npz",ring=ring,inner=inner,hr=hr,hi=hi)
