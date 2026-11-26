import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
f=np.load(S+r"\fitdata.npz"); r=np.load(P+r"\eye_split_R_r.npz")
U,T,front,blk=f['U'],f['T'],f['front'],f['blk']
ring=r['white_ring']; path=Path(ring)
fv=np.unique(T[front]); bv=np.unique(T[blk])
Pk=U[fv]
dB=cKDTree(U[bv,:2]).query(Pk[:,:2])[0]
dR=cKDTree(ring).query(Pk[:,:2])[0]
keep=(dB>0.5)&(dR>1.0)&path.contains_points(Pk[:,:2])
K=Pk[keep]; print('known pts',len(K))
rbf=RBFInterpolator(K[:,:2],K[:,2],kernel='thin_plate_spline',smoothing=2.0,neighbors=None)
res=rbf(K[:,:2])-K[:,2]; print('fit resid mean %.3f p99 %.3f max %.3f'%(np.abs(res).mean(),np.percentile(np.abs(res),99),np.abs(res).max()))
st=0.2; us=np.arange(-11,12,st); vs=np.arange(-11,11,st); G=np.stack(np.meshgrid(us,vs),-1).reshape(-1,2)
inside=path.contains_points(G); Hg=np.full(len(G),np.nan); Hg[inside]=rbf(G[inside]); Hg=Hg.reshape(len(vs),len(us))
hr=rbf(ring); print('rim h min %.2f max %.2f  dome max %.2f'%(hr.min(),hr.max(),np.nanmax(Hg)))
# old front surface over black area vs dome
Pb=U[np.unique(T[blk])]; ib=path.contains_points(Pb[:,:2])
print('black pts above dome: p50 %.2f p95 %.2f max %.2f'%tuple(np.percentile(Pb[ib,2]-rbf(Pb[ib,:2]),[50,95,100])))
np.savez(S+r"\dome_R.npz",K=K,ring=ring,hr=hr)
fig,ax=plt.subplots(1,2,figsize=(16,7))
im=ax[0].imshow(Hg,origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]]); plt.colorbar(im,ax=ax[0]); ax[0].contour(us,vs,Hg,levels=np.arange(0,8,0.5),colors='k',linewidths=0.4)
ax[0].set_title('clean dome h (mm above flat back)')
sc=ax[1].scatter(K[:,0],K[:,1],c=res,s=2,cmap='RdBu',vmin=-0.2,vmax=0.2); plt.colorbar(sc,ax=ax[1]); ax[1].set_title('fit residual'); ax[1].set_aspect('equal')
plt.savefig(S+r"\dome.png",dpi=70)
