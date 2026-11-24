import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage
z=np.load('vox.npz'); inside,D,lo,h=z['inside'],z['D'],z['lo'],float(z['h'])
inside=ndimage.binary_closing(inside,iterations=1)|inside
n=np.array(inside.shape)
P=np.array(json.load(open(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Parts/hoodieHorizontal.md')))
xs=lo[0]+(np.arange(n[0])+.5)*h; ys=lo[1]+(np.arange(n[1])+.5)*h; zs=lo[2]+(np.arange(n[2])+.5)*h
X,Y=np.meshgrid(xs,ys,indexing='ij')
d2=(X[...,None]-P[:,0])**2+(Y[...,None]-P[:,1])**2; w=1/(d2+1)**2
ZL=(w*P[:,2]).sum(-1)/w.sum(-1)
above=zs[None,None,:]>ZL[...,None]
T=3.47
rem=inside&above&(D>T)
lab,nl=ndimage.label(rem); sz=ndimage.sum(rem,lab,range(1,nl+1)); print('islands',nl,sorted(sz)[-6:])
print('remove vol cm3',rem.sum()*h**3/1000)
np.save('rem.npy',rem); np.save('ZL.npy',ZL)
fig,ax=plt.subplots(2,4,figsize=(24,12))
for i,x in enumerate([175,190,205,220]):
    a=ax[0,i]; I=int((x-lo[0])/h)
    img=inside[I].astype(int)+rem[I]
    a.imshow(img.T,origin='lower',extent=[lo[1],lo[1]+n[1]*h,lo[2],lo[2]+n[2]*h],cmap='viridis'); a.plot(ys,ZL[I],'w-',lw=.6)
    a.set_title(f'x={x}'); a.set_xlim(-30,55); a.set_ylim(82,162)
for i,zz in enumerate([95,110,130,145]):
    a=ax[1,i]; K=int((zz-lo[2])/h)
    img=inside[:,:,K].astype(int)+rem[:,:,K]
    a.imshow(img.T,origin='lower',extent=[lo[0],lo[0]+n[0]*h,lo[1],lo[1]+n[1]*h],cmap='viridis'); a.plot(P[:,0],P[:,1],'r.',ms=2)
    a.set_title(f'z={zz}')
plt.tight_layout(); plt.savefig('rem.png',dpi=65)
