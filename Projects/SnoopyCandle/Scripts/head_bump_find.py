import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
h=np.load(S+r"\headR.npz"); H,us,vs=h['H'],h['us'],h['vs']
ring=np.load(S+r"\domebuild_R3.npz")['ring']
G=np.stack(np.meshgrid(us,vs),-1).reshape(-1,2); Hf=H.reshape(-1)
dr=cKDTree(ring).query(G)[0]; ins=Path(ring).contains_points(G)
ok=np.isfinite(Hf)&~ins&(dr>0.25)
sel=np.where(ok)[0][::6]; keep=np.ones(len(sel),bool)
for it in range(4):
    rbf=RBFInterpolator(G[sel[keep]],Hf[sel[keep]],kernel='thin_plate_spline',smoothing=50.0,neighbors=200)
    r=Hf[sel]-rbf(G[sel]); keep=r<0.08
    print('iter',it,'excluded',(~keep).sum(),'resid p99 kept %.3f'%np.percentile(np.abs(r[keep]),99))
R=np.full(len(G),np.nan); R[ok]=Hf[ok]-rbf(G[ok])
R=R.reshape(H.shape)
np.savez(S+r"\bumpR.npz",R=R,us=us,vs=vs)
B=(R>0.1)
from scipy import ndimage as nd
lab,nl=nd.label(B); sz=nd.sum(B,lab,range(1,nl+1))*st*st if (st:=0.05) else 0
print('bump comps mm2',np.round(sorted(sz)[::-1][:6],3),'max height %.2f'%np.nanmax(R))
plt.figure(figsize=(10,12)); plt.imshow(R,origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]],vmin=-0.3,vmax=1.0,cmap='RdBu_r'); plt.colorbar()
plt.plot(ring[:,0],ring[:,1],'k-',lw=0.5); plt.xlim(us[0],us[-1]); plt.ylim(vs[0],vs[-1]); plt.savefig(S+r"\bump.png",dpi=60)
