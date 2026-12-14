from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parents[1];D=P/'Renders/2026-12-14_codex-body'
sys.argv=[__file__,str(P)]
exec((P/'Scripts/s01_measure.py').read_text().split('def r3')[0])
v,f,h=load()
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter,maximum_filter
fig,axes=plt.subplots(4,1,figsize=(14,13))
for ax,(axis,s,lo,hi,z0,z1) in zip(axes,[(1,-1,-48,48,12,54),(1,1,-48,48,12,54),(0,1,-115,40,20,56),(0,-1,-115,40,20,56)]):
 x,y,z=v.T;u=[y,x][axis];depth=v[:,axis]*s
 k=(u>lo)&(u<hi)&(z>z0)&(z<z1)&(depth>[35,98][axis])
 img=np.full(((z1-z0)*10+1,(hi-lo)*10+1),[35.,98.][axis])
 np.maximum.at(img,(((z[k]-z0)*10).astype(int),((u[k]-lo)*10).astype(int)),depth[k])
 im=gaussian_filter(maximum_filter(img,4),1.5)
 dy,dx=np.gradient(im)
 ax.imshow(np.arctan(10*(dy-dx*.5)),extent=[lo,hi,z0,z1],origin='lower',cmap='gray',vmin=-1.4,vmax=1.4)
 ax.set_xticks(np.arange(lo//5*5,hi,5));ax.set_yticks(np.arange(z0,z1,5));ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(D/'trim_map.png',dpi=100)
tri=v[f];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12)
cent=tri.mean(1)
wells={}
for name,w in json.loads((P/'Data/baseline_measurements.json').read_text())['wheels'].items():
 x0,y0,z0=w['center_xyz'];s=np.sign(x0)
 x,y,z=cent.T;u=y-y0;l=z-z0;r=np.hypot(u,l)
 m=(s*x>35)&(r>16)&(r<29)&(norm[:,1]*u+norm[:,2]*l<-.34*r)&(z>13)
 th=np.arctan2(l[m],u[m]);idx=np.rint(th*180/np.pi).astype(int)%360
 cap=np.full(360,w['tire_radius']+.3)
 np.minimum.at(cap,idx,r[m]-.32)
 cap=-maximum_filter(-cap,5,mode='wrap')
 wells[name]=cap.tolist()
 print(name,cap.min(),cap.max())
(P/'Validation/C2_sweeps.json').write_text(json.dumps(wells))
for s in [1,-1]:
 for zs in [26,30,32,34,38,41,44]:
  x,y,z=v.T
  print(s,zs,[round(float(max(y[(abs(x-i)<.5)&(abs(z-zs)<.45)]*s,default=0)),1) for i in [0,10,15,19,24,28,31,34,37,40,43]])
 for yy in [-94,-91,-88,-33,-31,-29,-27,-25,-23,19,24]:
  print(s,yy,[round(float(max(x[(abs(y-yy)<.35)&(abs(z-i)<.4)]*s,default=0)),2) for i in [37,39,41,43,44,45,46,47,48]])
