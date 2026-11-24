import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
d=np.load('dog2.npz'); v=d['v']
X0,X1,Z0,Z1,S=190,296,190,256,0.5
m=(v[:,0]>X0)&(v[:,0]<X1)&(v[:,2]>Z0)&(v[:,2]<Z1)&(v[:,1]<-20)
p=v[m]; ix=((p[:,0]-X0)/S).astype(int); iz=((p[:,2]-Z0)/S).astype(int)
H=np.full((int((X1-X0)/S)+1,int((Z1-Z0)/S)+1),-1e9)
np.maximum.at(H,(ix,iz),-p[:,1])
H=np.where(H<-1e8,np.nan,H); Hf=np.where(np.isnan(H),np.nanmin(H),H)
Hf=ndi.grey_dilation(Hf,size=3) # fill gaps from sparse sampling
fp=np.hypot(*np.mgrid[-40:41,-40:41])<=40
C=ndi.grey_closing(Hf,footprint=fp)
D=C-Hf
np.savez('pits.npz',H=Hf,C=C,D=D,X0=X0,Z0=Z0,S=S)
fig,ax=plt.subplots(1,2,figsize=(16,6))
ax[0].imshow(Hf.T,origin='lower',extent=[X0,X1,Z0,Z1],cmap='gray'); ax[0].set_title('front height (-y)')
im=ax[1].imshow(np.clip(D,0,6).T,origin='lower',extent=[X0,X1,Z0,Z1],cmap='magma'); ax[1].set_title('pit depth mm'); plt.colorbar(im)
plt.savefig('../../Renders/2026-11-16_head-top/34_face_pits.png',dpi=90)
lab,n=ndi.label(D>2)
for k in range(1,n+1):
    w=np.argwhere(lab==k)
    if len(w)<50: continue
    c=w.mean(0)*S+[X0,Z0]; print('pit',k,len(w)*S*S,'mm2 center',c.round(1),'x',(w[:,0].min()*S+X0,w[:,0].max()*S+X0),'z',(w[:,1].min()*S+Z0,w[:,1].max()*S+Z0))
