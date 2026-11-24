import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
t=np.load(S+r"\topR.npz"); us,vs=t['us'],t['vs']; h=np.load(S+r"\topH.npz"); H,dr=h['H'],h['dr']
hit=np.isfinite(H); gy,gx=np.gradient(np.where(hit,H,np.nan),0.05); g=np.nan_to_num(np.hypot(gx,gy),nan=9)
flat=hit&(g<0.25)&(H<0.9); lab,nl=nd.label(flat); sz=nd.sum(flat,lab,range(1,nl+1))
R=(lab==1+np.argmax(sz))
R=nd.binary_dilation(R,iterations=3)&hit&(H<0.9)&(dr>0.25)
print('cut cells',R.sum(),'mm2 %.3f'%(R.sum()*0.0025))
Rs=nd.gaussian_filter(np.pad(R,4).astype(float),0.7)
us2=np.r_[us[0]-0.05*np.arange(4,0,-1),us,us[-1]+0.05*np.arange(1,5)]; vs2=np.r_[vs[0]-0.05*np.arange(4,0,-1),vs,vs[-1]+0.05*np.arange(1,5)]
cs=plt.contour(us2,vs2,Rs,levels=[0.5]); polys=[p for p in cs.allsegs[0] if len(p)>6]
print('polys',len(polys)); np.savez(S+r"\rmpolys.npz",*polys)
