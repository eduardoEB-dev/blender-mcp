import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
t=np.load(S+r"\topR.npz"); T,us,vs=t['T'],t['us'],t['vs']
b=np.load(S+r"\domebuild_R2.npz"); ring=b['ring']; f=LinearNDInterpolator(np.vstack([ring,b['inner']]),np.r_[b['hr'],b['hi']])
G=np.stack(np.meshgrid(us,vs),-1); Dm=f(G.reshape(-1,2)).reshape(T.shape); H=T-Dm
dr=cKDTree(ring).query(G.reshape(-1,2))[0].reshape(T.shape)
np.savez(S+r"\topH.npz",H=H,dr=dr)
fig,ax=plt.subplots(figsize=(14,12))
im=ax.imshow(H,origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]],vmin=0,vmax=1.5,cmap='turbo'); plt.colorbar(im)
ax.contour(us,vs,H,levels=[0.7,0.9,1.2],colors=['w','k','m'],linewidths=0.6)
ax.plot(ring[:,0],ring[:,1],'w-',lw=0.3)
pts=np.array([[8.9,-6.13],[9.64,-6.08],[8.31,-5.79],[9.27,-5.79],[9.87,-5.71],[-9.82,1.42],[-9.64,1.55],[-9.27,1.77],[-9.24,1.94],[-8.97,2.02],[-9.42,2.07],[-9.67,2.13]])
ax.plot(pts[:,0],pts[:,1],'r+',ms=8)
ax.set_xlim(-11,11.5); ax.set_ylim(-9,4)
plt.savefig(S+r"\topH.png",dpi=60)
