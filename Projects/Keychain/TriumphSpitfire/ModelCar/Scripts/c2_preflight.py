import sys,pathlib,json,numpy as np
P=pathlib.Path(__file__).resolve().parents[1]
sys.argv=[__file__,str(P)]
exec((P/'Scripts/s01_measure.py').read_text().split('def r3')[0])
v,f,h=load()
assert h=='ca763dc1206122f34847bfe12dbe92621346cd7df96e586c7001c94acd089725'
wheels=json.loads((P/'Data/baseline_measurements.json').read_text())['wheels']
for name,w in wheels.items():
 print(name,w['center_xyz'],w['tread_x_span'],w['tire_radius'])
 x0,y0,z0=w['center_xyz'];x,y,z=v.T;x=x*np.sign(x0)
 for zz in range(39,48):
  k=(abs(y-y0)<1)&(abs(z-zz)<.25)&(x>30)
  if k.any(): print(zz,round(x[k].max(),2),end=' / ')
 print()
# First hit along a side-view ray via barycentric interpolation in YZ.
report={}
for name,w in wheels.items():
 x0,y0,z0=w['center_xyz'];edge=max(map(abs,w['tread_x_span']))+.2
 radius=w['tire_radius']+.3
 tri=v[f];tri[:,:,0]*=np.sign(x0)
 tri=tri[(tri[:,:,1].min(1)<=y0)&(tri[:,:,1].max(1)>=y0)]
 hits=[]
 for zz in np.arange(41.5,45.1,.05):
  a,b,c=tri.transpose(1,0,2);u=b-a;t=c-a
  det=u[:,1]*t[:,2]-u[:,2]*t[:,1]
  with np.errstate(divide='ignore',invalid='ignore'):
   i=((y0-a[:,1])*t[:,2]-(zz-a[:,2])*t[:,1])/det
   j=((zz-a[:,2])*u[:,1]-(y0-a[:,1])*u[:,2])/det
   k=(i>=0)&(j>=0)&(i+j<=1)
  if k.any():
   xx=max(a[k,0]+i[k]*u[k,0]+j[k]*t[k,0])
   if 40<xx<edge and zz-z0<radius:hits.append([round(float(q),4) for q in (xx,y0,zz,edge-xx,radius-zz+z0)])
 report[name]=dict(inboard_end=edge,old_disc_top=z0+radius,visible_hits_inside_cutter=hits)
 print(name,len(hits),max(hits,key=lambda row:min(row[-2:]),default=None))
(P/'Validation/C2_preflight.json').write_text(json.dumps(report,indent=2))

