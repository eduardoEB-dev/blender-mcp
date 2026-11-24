import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
g=np.load('occ.npz'); occ=g['occ']; xs,ys,zs=g['xs'],g['ys'],g['zs']; S=0.5
P=np.load('parts.npz')
def mask2(names,a,b,ga,gb):
    m=np.zeros((len(ga),len(gb)),bool)
    for n in names:
        p=P[n]; ia=np.clip(((p[:,a]-ga[0])/S).round().astype(int),0,len(ga)-1); ib=np.clip(((p[:,b]-gb[0])/S).round().astype(int),0,len(gb)-1)
        m[ia,ib]=True
    m=ndi.binary_closing(m,iterations=3); m=ndi.binary_fill_holes(m); return ndi.binary_dilation(m,iterations=4)
disk=lambda r:np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r
def fill(occ,axis,flip,names,a,b,ga,gb,tag):
    o=np.moveaxis(occ,axis,1)            # (A, depth, B)
    if flip: o=o[:,::-1,:]
    any_=o.any(1); first=np.where(any_,o.argmax(1),o.shape[1])
    H=-first.astype(float); H[~any_]=-o.shape[1]
    C=ndi.grey_closing(H,footprint=disk(34)); D=(C-H)*S
    F=(D>1.0)&mask2(names,a,b,ga,gb)&any_
    env=(-C).astype(int)
    ii,jj=np.where(F)
    for i,j in zip(ii,jj): o[i,env[i,j]:first[i,j],j]=True
    print(tag,'filled cols',len(ii),'pit area mm2',round(len(ii)*S*S))
    plt.figure(figsize=(8,6)); plt.imshow(np.where(F,np.clip(D,0,20),np.nan).T,origin='lower',cmap='magma'); plt.contour(mask2(names,a,b,ga,gb).T,[0.5],colors='c'); plt.title(tag)
    plt.savefig(f'../../Renders/2026-11-16_head-top/50_fill_{tag}.png',dpi=80); plt.close()
# front: rays along +y from y min -> axis 1 already depth, no flip
fill(occ,1,False,['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushNose','PlushTongue'],0,2,xs,zs,'front')
# left side (from low x): depth axis 0 -> moveaxis(0,1): (y, x, z)
fill(occ,0,False,['PlushEarL'],1,2,ys,zs,'left')
fill(occ,0,True,['PlushEarR'],1,2,ys,zs,'right')
np.savez_compressed('occ_filled.npz',occ=occ,xs=xs,ys=ys,zs=zs)
print('vol cm3',occ.sum()*S**3/1000)
