import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
d=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
h=np.load(S+r"\headR.npz"); H,us,vs=h['H'],h['us'],h['vs']; st=0.05
R=np.load(S+r"\bumpR.npz")['R']; ring=np.load(S+r"\domebuild_R3.npz")['ring']
G=np.stack(np.meshgrid(us,vs),-1); Gf=G.reshape(-1,2)
ins=Path(ring).contains_points(Gf).reshape(H.shape); dr=cKDTree(ring).query(Gf)[0].reshape(H.shape)
zone=(G[...,0]>-11)&(G[...,1]>-6)&(G[...,1]<2.5)
bump=zone&np.nan_to_num(R>0.08)&~ins
lab,nl=nd.label(bump); sz=nd.sum(bump,lab,range(1,nl+1)); bump=lab==1+np.argmax(sz)
print('bump area mm2 %.2f max h %.2f'%(bump.sum()*st*st,np.nanmax(np.where(bump,R,np.nan))))
m=nd.binary_dilation(bump,iterations=3)|(zone&(ins|(dr<0.3))&nd.binary_dilation(bump,iterations=30))
m=nd.binary_fill_holes(m); lab,nl=nd.label(m); m=lab==1+np.argmax(nd.sum(m,lab,range(1,nl+1)))
# fit surface (refit on clean head pts)
Hf=H.reshape(-1); ok=np.isfinite(Hf)&~ins.reshape(-1)&(dr.reshape(-1)>0.25)&(np.nan_to_num(R.reshape(-1))<0.08)
sel=np.where(ok)[0][::5]
rbf=RBFInterpolator(Gf[sel],Hf[sel],kernel='thin_plate_spline',smoothing=50.0,neighbors=200)
cs=plt.contour(us,vs,nd.gaussian_filter(m.astype(float),1.0),levels=[0.5]); loop=max(cs.allsegs[0],key=len)[:-1]
q=np.vstack([loop,loop[:1]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s_=np.arange(0,L[-1],0.06)
loop=np.c_[np.interp(s_,L,q[:,0]),np.interp(s_,L,q[:,1])]
Gi=G[::2,::2].reshape(-1,2); mi=m[::2,::2].reshape(-1); Gi=Gi[mi]; Gi=Gi[cKDTree(loop).query(Gi)[0]>0.07]
pts=np.vstack([loop,Gi]); hb=rbf(pts)
np.savez(S+r"\bcut.npz",pts=pts,nl=len(loop),hb=hb); print('loop',len(loop),'pts',len(pts),'fit h range %.2f-%.2f'%(hb.min(),hb.max()))
