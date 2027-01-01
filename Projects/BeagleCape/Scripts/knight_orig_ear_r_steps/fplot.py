import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A,B=np.load('grid.npy'); d=np.load('fields.npz'); R,T,Om=d['R'],d['T'],d['Om']; poly=np.load('poly.npy')
fig,ax=plt.subplots(1,3,figsize=(24,8))
for x,M,t,v in [(ax[0],T,'T top',(-12,14)),(ax[1],R,'R root',(-12,14)),(ax[2],T-R,'thickness',(-1,14))]:
    im=x.pcolormesh(A,B,np.where(Om,M,np.nan),shading='auto',vmin=v[0],vmax=v[1]); plt.colorbar(im,ax=x); x.plot(poly[:,0],poly[:,1],'k-',lw=.8)
    x.contour(A,B,np.where(Om,M,np.nan),levels=np.arange(-14,16,2),colors='w',linewidths=.4)
    x.set_aspect('equal'); x.set_title(t); x.set_xlim(-14,22); x.set_ylim(-23,22)
plt.savefig('fields.png',dpi=55)
