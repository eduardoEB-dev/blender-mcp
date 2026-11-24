# fill part pockets into coverage field with smooth fractional envelope -> cov_filled.npz + added.npz
import numpy as np
from scipy import ndimage as ndi
g=np.load('cov.npz'); cov=g['cov'].copy(); xs,ys,zs=g['xs'],g['ys'],g['zs']; S=0.5
occ0=cov>0.5; P=np.load('parts.npz')
def mask2(names,a,b,ga,gb):
    m=np.zeros((len(ga),len(gb)),bool)
    for n in names:
        p=P[n]; ia=np.clip(((p[:,a]-ga[0])/S).round().astype(int),0,len(ga)-1); ib=np.clip(((p[:,b]-gb[0])/S).round().astype(int),0,len(gb)-1); m[ia,ib]=True
    m=ndi.binary_closing(m,iterations=3); m=ndi.binary_fill_holes(m); return ndi.binary_dilation(m,iterations=4)
disk=lambda r:np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r
def fill(axis,flip,names,a,b,ga,gb,tag):
    c=np.moveaxis(cov,axis,1); o=np.moveaxis(occ0,axis,1)
    if flip: c=c[:,::-1,:]; o=o[:,::-1,:]
    any_=o.any(1); first=np.where(any_,o.argmax(1),o.shape[1]).astype(float)
    H=-first; C=ndi.grey_closing(H,footprint=disk(34)); D=(C-H)*S
    F=(D>1.0)&mask2(names,a,b,ga,gb)&any_
    Cs=ndi.gaussian_filter(C,3.0); e=-Cs      # smooth envelope (voxel index, float)
    k=np.arange(o.shape[1])[None,:,None]
    frac=np.clip(k+0.5-(e[:,None,:]-0.5),0,1)   # fractional coverage from envelope
    inside=(k<first[:,None,:])&F[:,None,:]
    np.maximum(c,np.where(inside,frac,0).astype(np.float32),out=c)
    print(tag,'cols',int(F.sum()))
fill(1,False,['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushNose','PlushTongue'],0,2,xs,zs,'front')
fill(0,False,['PlushEarL'],1,2,ys,zs,'left')
fill(0,True,['PlushEarR'],1,2,ys,zs,'right')
np.savez_compressed('cov_filled.npz',cov=cov)
np.savez_compressed('added.npz',added=(cov>0.5)&~occ0)
print('vol',cov.sum()*S**3/1000)
