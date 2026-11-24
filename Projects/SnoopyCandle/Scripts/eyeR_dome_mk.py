import numpy as np
from scipy.interpolate import RBFInterpolator
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
d=np.load(S+r"\dome_R.npz"); ring=d['ring']; K=d['K']
rbf=RBFInterpolator(K[:,:2],K[:,2],kernel='thin_plate_spline',smoothing=2.0)
st=0.25; us=np.arange(-12,12,st); G=np.stack(np.meshgrid(us,us),-1).reshape(-1,2)
from scipy.spatial import cKDTree
pth=Path(ring); G=G[pth.contains_points(G)]; G=G[cKDTree(ring).query(G)[0]>0.12]
np.savez(S+r"\domebuild_R.npz",ring=ring,inner=G,hr=rbf(ring),hi=rbf(G))
print(len(ring),len(G))
