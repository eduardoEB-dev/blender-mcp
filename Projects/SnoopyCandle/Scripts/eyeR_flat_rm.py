import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
t=np.load(S+r"\topR.npz"); us,vs=t['us'],t['vs']; h=np.load(S+r"\topH.npz"); H,dr=h['H'],h['dr']
hit=np.isfinite(H); keep=hit&((H>0.9)|(dr<0.6))
R=hit&~keep
R=nd.binary_opening(R,iterations=1)
lab,nl=nd.label(R); sz=nd.sum(R,lab,range(1,nl+1))*0.0025
print('regions mm2',np.round(sz,3))
R=np.isin(lab,1+np.where(sz>0.05)[0])
R=nd.binary_dilation(R,iterations=1)&~(hit&(H>0.9)&(dr>=0.6))  # push 1 cell into air/ring edge only
Rs=nd.gaussian_filter(np.pad(R,4).astype(float),1.0)
us2=np.r_[us[0]-4*0.05+np.arange(4)*0.05,us,us[-1]+0.05*(1+np.arange(4))]; vs2=np.r_[vs[0]-4*0.05+np.arange(4)*0.05,vs,vs[-1]+0.05*(1+np.arange(4))]
cs=plt.contour(us2,vs2,Rs,levels=[0.5])
polys=[p for p in cs.allsegs[0] if len(p)>8]
from matplotlib.path import Path
areas=[0.5*abs(np.dot(p[:,0],np.roll(p[:,1],1))-np.dot(p[:,1],np.roll(p[:,0],1))) for p in polys]
print('polys',len(polys),'areas',np.round(areas,3))
np.savez(S+r"\rmpolys.npz",*polys)
plt.figure(figsize=(14,8)); plt.imshow(np.where(hit,H,np.nan),origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]],vmin=0,vmax=1.5,cmap='turbo')
for p in polys: plt.plot(p[:,0],p[:,1],'k-',lw=1)
plt.xlim(-11,11.5); plt.ylim(-9,4); plt.savefig(S+r"\rm.png",dpi=60)
