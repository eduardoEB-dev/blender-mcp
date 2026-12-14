import sys,pathlib,json,numpy as np
P=pathlib.Path(__file__).resolve().parents[1]
D=P/'Renders/2026-12-14_codex-body';D.mkdir(exist_ok=True)
sys.argv=[__file__,str(P)]
exec((P/'Scripts/s01_measure.py').read_text().split('def r3')[0])
v,f,h=load()
assert h=='ca763dc1206122f34847bfe12dbe92621346cd7df96e586c7001c94acd089725'
wheels=json.loads((P/'Data/baseline_measurements.json').read_text())['wheels']
import matplotlib.pyplot as plt
fig,axes=plt.subplots(4,5,figsize=(14,9))
for (name,w),row in zip(wheels.items(),axes):
 x0,y0,z0=w['center_xyz'];end=max(map(abs,w['tread_x_span']))+.2
 yc=-68.96 if y0<0 else 60.96
 x,y,z=v.T;x=x*np.sign(x0);u=y-yc;z=z-20
 for a,t in zip(row,[-10,5,25,90,165]):
  c,d=np.cos(np.radians(t)),np.sin(np.radians(t))
  mask=(abs(u*d-z*c)<.28)&(x>35)
  a.scatter(x[mask],(u*c+z*d)[mask],s=2)
  a.fill_between([35,end],17,20.5/(c if t<0 else 1),alpha=.25,color='red')
  a.set(xlim=(36,48),ylim=(17,24),title=name+' '+str(t));a.grid()
fig.tight_layout();fig.savefig(D/'sections.png',dpi=90)
results={}
for name,w in wheels.items():
 x0,y0,z0=w['center_xyz'];end=max(map(abs,w['tread_x_span']))+.2
 yc=-68.96 if y0<0 else 60.96
 tri=v[f];tri[:,:,0]*=np.sign(x0)
 tri=tri[(tri[:,:,0].max(1)>38)&(abs(tri[:,:,1].mean(1)-yc)<25)&(tri[:,:,2].min(1)<45)]
 a,b,c=tri.transpose(1,0,2);u=b-a;t=c-a
 det=u[:,1]*t[:,2]-u[:,2]*t[:,1]
 # side rays, report exposed fender where outer wall is continuous above the air gap
 def hit(angle,r):
  y=yc+r*np.cos(np.radians(angle));z=20+r*np.sin(np.radians(angle))
  with np.errstate(invalid='ignore',divide='ignore'):
   i=((y-a[:,1])*t[:,2]-(z-a[:,2])*t[:,1])/det
   j=((z-a[:,2])*u[:,1]-(y-a[:,1])*u[:,2])/det
   k=(i>=0)&(j>=0)&(i+j<=1)
  return float(max(a[k,0]+i[k]*u[k,0]+j[k]*t[k,0],default=0))
 results[name]={}
 for angle in [18,22,25,28,32,35,40]:
  row=[round(hit(angle,r),4) for r in [20.1,20.2,20.3,20.4,20.5,20.6,21,22,23]]
  print(name,angle,end,row);results[name][angle]=row
(P/'Validation/C2_new_disc.json').write_text(json.dumps(results,indent=2))
fig,axes=plt.subplots(4,2,figsize=(12,8))
x,y,z=v.T
for row,xx in zip(axes,[0,14,22,32]):
 for ax,(lo,hi) in zip(row,[(-36,10),(30,75)]):
  m=(abs(x-xx)<.55)&(y>lo)&(y<hi)&(z>35)
  ax.scatter(y[m],z[m],s=.5);ax.set(xlim=(lo,hi),ylim=(35,80 if lo<0 else 65),ylabel='X '+str(xx));ax.grid()
fig.tight_layout();fig.savefig(D/'interfaces.png',dpi=85)
for level in [53.5,55,56,56.5,58,60,65]:
 for lo,hi in [(-40,-1),(44,78)]:
  m=(abs(z-level)<.15)&(y>lo)&(y<hi)
  if m.any(): print(level,lo,v[m].min(0).round(2),v[m].max(0).round(2))
fig,axes=plt.subplots(3,2,figsize=(12,9))
for ax,level in zip(axes.flat,[48,53.5,56.5,59,62,70]):
 m=(abs(z-level)<.22)&(y>-40)&(y<8)
 ax.scatter(x[m],y[m],s=1);ax.set(xlim=(-45,45),ylim=(-40,8),title=str(level));ax.grid()
fig.tight_layout();fig.savefig(D/'cowl.png',dpi=85)
fig,axes=plt.subplots(1,2,figsize=(11,4.8),sharey=True)
for ax,(name,w) in zip(axes,list(wheels.items())[:2]):
 x0,y0,z0=w['center_xyz'];edge=max(map(abs,w['tread_x_span']))+.2
 ang=np.radians(25)
 u=y+68.96;r=u*np.cos(ang)+(z-20)*np.sin(ang);out=x*np.sign(x0)
 sel=(abs((z-20)*np.cos(ang)-u*np.sin(ang))<.32)&(out>37)&(r>17.5)&(r<23)
 ax.fill_between([37,edge],17,20.5,color='#ea7253',alpha=.24,label='Specified disc')
 ax.scatter(out[sel],r[sel],s=6,color='#273d52',label='Source section')
 stl=np.fromfile(P/'Exports/W_wheels/W1_tire.stl',dtype='3f4,(3,3)f4,u2',offset=84)['f1'].reshape(-1,3)
 xx=stl[:,2]+31.2305;rr=np.hypot(stl[:,0],stl[:,1])
 xs=np.unique(xx)
 ax.plot(xs,[max(rr[xx==q]) for q in xs],lw=2,color='#147768',label='C1 tire')
 ax.set(xlim=(37.5,47),ylim=(17.5,23),title=name.replace('_',' ').title()+'   /   25° section',xlabel='Outward X (mm)')
 ax.annotate('Lip inside disc',xy=(edge-.45,20.25),xytext=(40,22),arrowprops={'arrowstyle':'->'})
 ax.legend(loc='lower left',fontsize=8)
axes[0].set_ylabel('Radius from new axle (mm)')
fig.tight_layout();fig.savefig(D/'front_lips.png',dpi=115)
