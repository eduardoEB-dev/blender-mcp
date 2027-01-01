import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load('grid.npy'); g=A[0]
H=np.load('Hmulti.npy'); HO=H[...,0]; HH=np.load('HH.npy'); cov=HO-HH
fr=np.array(json.load(open('picks.json')))+[85,0,0]; bk=np.array(json.load(open('back.json')))+[85,0,0]
def tof(P): q=P-c; return np.c_[q@a,q@b,q@n]
FR,BK=tof(fr),tof(bk)
gy,gx=np.gradient(np.nan_to_num(HO,nan=-50),0.25)
jump=np.hypot(gx,gy)>4
jump=jump|(nd.binary_dilation(jump,iterations=2)&(B<-17))
vis=(cov<0.2)&~np.isnan(HO)&~jump
seed=(np.abs(B[:,0]-(-3))).argmin(),(np.abs(g-6)).argmin()
lab,_=nd.label(vis); Z=lab==lab[seed]
nh=(~np.isnan(H)).sum(2); gap=H[...,1]-H[...,2]
fig,ax=plt.subplots(1,2,figsize=(18,9))
ax[0].pcolormesh(A,B,Z+0.5*jump,shading='auto'); ax[1].pcolormesh(A,B,HO,shading='auto',vmin=-12,vmax=14)
for x in ax:
    x.plot(FR[:,0],FR[:,1],'r.',BK[:,0],BK[:,1],'c.'); x.set_aspect('equal'); x.set_xlim(-14,22); x.set_ylim(-23,22); x.grid(alpha=.3)
plt.savefig('mask.png',dpi=55); np.save('Zvis.npy',Z)
print('Z cells',Z.sum(),'a range',A[Z].min(),A[Z].max(),'b',B[Z].min(),B[Z].max())
