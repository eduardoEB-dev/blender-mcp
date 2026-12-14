from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parents[1]
exec((P/'Scripts/c2_stock.py').read_text().split('results=[]')[0])
out={}
for s in [1,-1]:
 side='L' if s==1 else 'R'
 for name,axis,d,u0,z0,w,h in [('head',1,-1,34.4*s,41.9,5.65,5.65),('amber',1,-1,31.4*s,26.55,3.6,1.25),('tail',1,1,25.9*s,40.15,7.45,2.05),('marker',0,s,-91.1,38.55,3,1.15),('T1',1,-1,19*s,31.25,2.25,2.25),('T2',1,1,16*s,31.4,2.25,2.25)]:
  a,b=((0,2) if axis==1 else (1,2))
  m=(tri[:,:,a].min(1)<=u0+w+1)&(tri[:,:,a].max(1)>=u0-w-1)&(tri[:,:,b].min(1)<=z0+h+1)&(tri[:,:,b].max(1)>=z0-h-1)&(tri[:,:,axis].mean(1)*d>0)
  t=tri[m];o=t[:,0];e=t[:,1]-o;q=t[:,2]-o
  det=e[:,a]*q[:,b]-e[:,b]*q[:,a];vals=[]
  for i in np.linspace(-1,1,25):
   for j in np.linspace(-1,1,15):
    if name in ('head','T1','T2') and i*i+j*j>1:continue
    du=u0+i*w-o[:,a];dz=z0+j*h-o[:,b]
    with np.errstate(divide='ignore',invalid='ignore'):
     l=(du*q[:,b]-dz*q[:,a])/det;r=(dz*e[:,a]-du*e[:,b])/det
     k=(l>=0)&(r>=0)&(l+r<=1)
     vals.append(max((o[k,axis]+l[k]*e[k,axis]+r[k]*q[k,axis])*d,default=0))
  print(name,side,round(min(vals),3),round(max(vals),3))
  out[name+side]=[axis,d,u0,z0,w,h,round(min(vals),3),round(max(vals),3)]
out['method']='Source GLB side rays, 25 x 15 samples within selected trim outlines. [axis, direction, transverse center, z, transverse half-size, z half-size, min outward, max outward]. T1/T2 sample pin lands.'
out['front_handle_yz']=[-33,-23,42.4,47.9];out['retained_handle_yz']=[19,29,42,48]
out['bumper_boxes_xyz']=[[-48,48,-123,-109,29.35,34.7],[-48,48,111,123,28.6,34.25]]
(P/'Validation/C2_bounds.json').write_text(json.dumps(out,indent=2))
