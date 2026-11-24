import numpy as np
from hf import *
out=[]
for fnm in ['scene.npz','scene_side.npz']:
    Dd=np.load(fnm); V=Dd['head_v'];T=Dd['head_t']; p=V[T]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None]
    fc=p.mean(1)-c; near=(fc@u>-60)&(fc@u<35)&(fc@v>-56)&(fc@v<35)&(np.abs(fc@nw)<45)
    top=((fn[:,2]>0.97)&(p[:,:,2].mean(1)>255))
    out.append(raster(V,T,'max',near&(fn@nw>0.05)&~top))
d=out[1]-out[0]; d[~np.isfinite(d)]=np.nan
Eb=np.load('Eb.npy'); dEar=ndimage.distance_transform_edt(~Eb)*G
F=np.load('field_s.npz'); Wm=F['W']>0
for lo,hi in [(0,1),(1,2),(2,4),(4,8)]:
    m=(dEar>=lo)&(dEar<hi)&Wm
    print('ear-seam band %g-%g mm: max |dh| %.3f'%(lo,hi,np.nanmax(np.abs(d[m]))))
print('overall max |dh| in region %.3f'%np.nanmax(np.abs(np.where(Wm,d,np.nan))))
