import numpy as np,json
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
J=json.load(open("rays.json"))
c=np.array([201.4,4.3]);d=np.array([9.3,36.6]);d/=np.linalg.norm(d);n=np.array([d[1],-d[0]])
T=np.arange(-180,180);Z=56+np.arange(80)*0.5
Rm=np.full((360,80),np.nan);Out=np.zeros((360,80),bool)
for i,t in enumerate(T):
    u=d*np.cos(np.radians(t))+n*np.sin(np.radians(t))
    for j,h in enumerate(J[str(t)]):
        if h is None: continue
        Rm[i,j]=h[0]; Out[i,j]=(h[1]*u[0]+h[2]*u[1])>0
np.savez("rmap.npz",T=T,Z=Z,R=Rm,O=Out)
fig,ax=plt.subplots(1,2,figsize=(24,8))
A=np.where(Out,Rm,np.nan)
im=ax[0].imshow(A.T,origin='lower',extent=[-180,180,56,96],aspect='auto',cmap='jet',vmin=12,vmax=30);plt.colorbar(im,ax=ax[0]);ax[0].set_title('outer skin r (nan=hole/inner hit)')
ax[0].axhline(84.7,color='k');ax[0].axvline(0,color='k',lw=.5)
# mirrored front: back theta t uses front angle 180-t
idx=lambda t:(np.round(t)+180).astype(int)%360
Mf=A[idx(np.sign(T)*(180-np.abs(T)))] 
im=ax[1].imshow((A-Mf).T,origin='lower',extent=[-180,180,56,96],aspect='auto',cmap='bwr',vmin=-4,vmax=4);plt.colorbar(im,ax=ax[1]);ax[1].set_title('existing - mirrored front (back half valid)')
ax[1].set_xlim(-90,90)
for a in ax:a.grid(alpha=.3)
plt.savefig("rmap.png",dpi=55)
for t in [0,-20,20,-40,40]:
    i=t+180; print(t,[ (z, None if np.isnan(A[i,j]) else round(A[i,j],1), None if np.isnan(Mf[i,j]) else round(Mf[i,j],1)) for j,z in enumerate(Z) if j%4==0])
