import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
t=np.load(S+r"\topR.npz"); us,vs=t['us'],t['vs']; h=np.load(S+r"\topH.npz"); H,dr=h['H'],h['dr']
hit=np.isfinite(H)
gy,gx=np.gradient(np.where(hit,H,np.nan),0.05); g=np.hypot(gx,gy)
shelf=hit&(dr>=0.6)&(H<0.9)
lab,nl=nd.label(shelf); sz=nd.sum(shelf,lab,range(1,nl+1))*0.0025
# width of each shelf component (max distance to its edge)
wid=[nd.distance_transform_edt(lab==i+1).max()*0.05*2 for i in range(nl)]
print('low cells outside ring band: comps',nl,'areas mm2',np.round(sz,3),'max widths mm',np.round(wid,2))
# flat = low slope (<0.25) AND low (<0.9) anywhere incl ring band
flat=hit&(np.nan_to_num(g,nan=9)<0.25)&(H<0.9)
lab2,n2=nd.label(flat); s2=nd.sum(flat,lab2,range(1,n2+1))*0.0025
print('low+flat patches (any): n',n2,'largest mm2',np.round(np.sort(s2)[::-1][:6],3))
# ring band: max width of ring top within 0.1 of local max -> flat top?
print('ring band H p50 %.2f p95 %.2f'%tuple(np.nanpercentile(H[hit&(dr<0.6)],[50,95])))
fig,ax=plt.subplots(figsize=(14,8)); ax.imshow(np.where(hit,H,np.nan),origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]],vmin=0,vmax=1.5,cmap='turbo')
ax.contour(us,vs,flat.astype(float),[0.5],colors='m',linewidths=1.2); ax.contour(us,vs,shelf.astype(float),[0.5],colors='k',linewidths=0.8)
ax.set_xlim(-11,11.5); ax.set_ylim(-10,10.5); plt.savefig(S+r"\chk.png",dpi=60)
