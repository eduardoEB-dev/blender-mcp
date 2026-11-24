import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
d=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
X=np.load(S+r"\rimC.npy")-O; C=np.c_[X@e1,X@e2,X@n]
old=np.load(S+r"\dome_R.npz"); K=old['K']; ring=old['ring']
K2=np.vstack([K,C[::max(1,len(C)//300)]])
rbf=RBFInterpolator(K2[:,:2],K2[:,2],kernel='thin_plate_spline',smoothing=1.0)
# densify ring to ~0.1 spacing
q=np.vstack([ring,ring[:1]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s=np.arange(0,L[-1],0.1)
ringd=np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]
st=0.1; us=np.arange(-12,12,st); G=np.stack(np.meshgrid(us,us),-1).reshape(-1,2)
G=G[Path(ringd).contains_points(G)]; G=G[cKDTree(ringd).query(G)[0]>0.05]
np.savez(S+r"\domebuild_R3.npz",ring=ringd,inner=G,hr=rbf(ringd),hi=rbf(G))
print(len(ringd),len(G))
