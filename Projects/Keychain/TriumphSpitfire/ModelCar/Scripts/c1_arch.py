import sys, pathlib,json,numpy as np, matplotlib.pyplot as plt
P=pathlib.Path(__file__).resolve().parents[1]
D=P/'Renders/2026-12-14_codex-wheel';D.mkdir(exist_ok=True)
sys.argv=[__file__,str(P)]
exec((P/'Scripts/s01_measure.py').read_text().split('def r3')[0])
v,f,h=load()
assert h.startswith('ca763dc1206122f3')
centers=[(1,-68.96),(-1,-68.96),(1,60.96),(-1,60.96)]
fig,ax=plt.subplots(4,7,figsize=(14,8),sharex=True,sharey=True)
for row,(s,y) in zip(ax,centers):
 x,u,z=v.T;x=x*s;u=u-y;z=z-21
 for a,t in zip(row,range(0,181,30)):
  c,d=np.cos(np.radians(t)),np.sin(np.radians(t))
  mask=(abs(u*d-z*c)<.7)&(x>26)
  a.scatter(x[mask],(u*c+z*d)[mask],s=.3);a.set(xlim=(28,49),ylim=(14,30),title=str(t));a.grid()
fig.tight_layout();fig.savefig(D/'survey.png',dpi=85)
tri=v[f];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
p=tri.mean(axis=1)
fig,axes=plt.subplots(4,1,figsize=(12,8))
for a,(s,y) in zip(axes,centers):
 x,u,z=p.T;x=x*s;u=u-y;z=z-21;r=np.hypot(u,z)
 mask=(x>32)&(x<46)&(r>16)&(r<26)&(z>-15)&(n[:,1]*u+n[:,2]*z<-.5*r)
 a.scatter(np.degrees(np.arctan2(z,u)) [mask]%360,r[mask],c=x[mask],s=1);a.set(ylim=(16,25));a.grid()
fig.tight_layout();fig.savefig(D/'inward.png',dpi=90)
from scipy.ndimage import maximum_filter1d
results={}
for label,(s,y) in zip(['FL','FR','RL','RR'],centers):
 results[label]={}
 fig,axes=plt.subplots(3,1,figsize=(10,7),sharex=True,sharey=True)
 for a,od in zip(axes,[40,41,42]):
  R=od/2
  x,u,z=p.T;x=x*s;u=u-y;z=z-R;r=np.hypot(u,z)
  m=(abs(x-38.2305)<7)&(r>18)&(r<27)&(z>-14)&(n[:,1]*u+n[:,2]*z<-.45*r)
  x=x[m];r=r[m];t=(np.degrees(np.arctan2(z[m],u[m]))+80)%360-80
  idx=np.floor(t+80).astype(int);mx=np.zeros(360);np.maximum.at(mx,idx,x)
  lip=x>=maximum_filter1d(mx,3)[idx]-2
  ang=np.arange(14)*np.pi/48;xx=1+6*np.sin(ang);drop=5*(1-np.cos(ang))
  dr=r-R+np.interp(abs(x-38.2305),np.r_[xx,7],np.r_[drop,drop[-1]+7-xx[-1]])
  row={}
  for name,k,color in [('well',~lip,'#587d96'),('lip',lip,'#d65127')]:
   i=np.argmin(np.where(k,dr,np.inf))
   row[name]=[round(float(q),3) for q in (dr[i],t[i],x[i],r[i])]
   a.scatter(t[k],dr[k],s=.35,c=color,label=name+' %.2f mm'%dr[i])
  print(label,od,row);results[label][od]=row
  a.axhline(.5,color='k',ls='--');a.set(ylabel=str(od)+' mm OD',ylim=(-2,5),xlim=(-60,240));a.legend(loc='upper right',markerscale=6)
 axes[0].set_title(label+'    |    Radial clearance (mm) by section');axes[-1].set_xlabel('Degrees from +Y toward roof');fig.tight_layout();fig.savefig(D/(label+'.png'))
(P/'Validation/C1_arch.json').write_text(json.dumps(results,indent=2))


