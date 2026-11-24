import numpy as np,json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ni
from matplotlib.path import Path
S="C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6a01ea2b-0d28-4725-b87c-ff69bb2d39d8/scratchpad/"
d=np.load(S+'hm.npz'); Y,xs,zs=d['Y'],d['xs'],d['zs']; h=.1
J=json.load(open('Scripts/emblem.json')); print(J.keys(),J['floor'],len(J['outline']),type(J['outline'][0][0]), J['pocket'] if 'pocket' in J else '')
O=np.array(J['outline'][0]); print(O.min(0),O.max(0),len(O))
Yf=np.nan_to_num(Y,nan=-30)
gz,gx=np.gradient(Yf,h); sl=np.hypot(gx,gz)
# floor: flat comp at center
fl=ni.label(sl<.25)[0]; ic=fl[int((35-zs[0])/h),int((2-xs[0])/h)]; F=fl==ic
A=np.c_[xs[np.where(F)[1]],zs[np.where(F)[0]],np.ones(F.sum())]; co,res,_,_=np.linalg.lstsq(A,Y[F],rcond=None); print('floor plane y=%.4f x %+.4f z %+.3f'%tuple(co),'area',F.sum()*h*h,'resid',(Y[F]-A@co).std(),'range',(Y[F]-A@co).min(),(Y[F]-A@co).max())
X,Z=np.meshgrid(xs,zs)
print('floor ext',X[F].min(),X[F].max(),Z[F].min(),Z[F].max())
# wall = region around floor still steep; grow from floor through slope>.25
W=ni.binary_dilation(F,iterations=4)|F
st=(sl>.25)
lab=ni.label(st|F)[0]; 
# rim = where depth from plane stops rising. Sample radial profiles
P=co[0]*X+co[1]*Z+co[2]; D=P-Y  # depth of surface above floor plane
np.savez(S+'fit.npz',F=F,D=D,sl=sl,co=co)
c=(1.75,36)
rim=[]
for a in np.radians(np.arange(0,360,15)):
    r=np.arange(5,30,.1); px=c[0]+r*np.cos(a); pz=c[1]+r*np.sin(a)
    dd=ni.map_coordinates(D,[(pz-zs[0])/h,(px-xs[0])/h],order=1); ss=ni.map_coordinates(sl,[(pz-zs[0])/h,(px-xs[0])/h],order=1)
    i0=np.argmax(dd>.15);
    # first index past wall, slope < .35
    i1=i0+np.argmax(ss[i0+2:]<.35)+2
    rim.append((int(np.degrees(a)),round(px[i0],2),round(pz[i0],2),round(px[i1],2),round(pz[i1],2),round(dd[i1],2),round(r[i1]-r[i0],2)))
for q in rim: print(q)
