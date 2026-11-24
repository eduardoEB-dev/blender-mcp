# anti-aliased coverage field (0.5 mm cells) from 0.25 mm ray columns; pockets along y filled first->last
import numpy as np
r=np.load('rays_f.npz'); h=r['hits']; fx=r['xs']; fz=r['zs']; S=0.5; R=int(round(S/(fx[1]-fx[0])))
xs=np.arange(160,322,S); zs=np.arange(150,270,S); ye=np.arange(-110,74+1e-9,S); ys=ye[:-1]+S/2
cov=np.zeros((len(xs),len(ys),len(zs)),np.float32)
order=np.lexsort((h[:,2],h[:,1],h[:,0])); h=h[order]
keys=h[:,0]*100000+h[:,1]; brk=np.r_[0,np.where(np.diff(keys)!=0)[0]+1,len(h)]
for a,b in zip(brk[:-1],brk[1:]):
    i,j=int(h[a,0]),int(h[a,1]); y=h[a:b,2]
    if len(y)<2: continue
    y0,y1=y[0],y[-1]
    c=np.clip(np.minimum(y1,ye[1:])-np.maximum(y0,ye[:-1]),0,S)/S
    cov[i//R,:,j//R]+=c/(R*R)
cov=np.clip(cov,0,1)
np.savez_compressed('cov.npz',cov=cov,xs=xs,ys=ys,zs=zs)
print('cov',cov.shape,'vol cm3',cov.sum()*S**3/1000)
