import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ndi
r=np.load('rays.npz'); h=r['hits']; xs=r['xs']; zs=r['zs']; S=0.5
ys=np.arange(-110,74,S)+S/2
occ=np.zeros((len(xs),len(ys),len(zs)),bool); bad=np.zeros((len(xs),len(zs)),bool)
order=np.lexsort((h[:,2],h[:,1],h[:,0])); h=h[order]
keys=h[:,0]*100000+h[:,1]; brk=np.r_[0,np.where(np.diff(keys)!=0)[0]+1,len(h)]
for a,b in zip(brk[:-1],brk[1:]):
    i,j=int(h[a,0]),int(h[a,1]); y=h[a:b,2]
    y=y[np.r_[True,np.diff(y)>0.01]]
    if len(y)<2: bad[i,j]=True; continue
    occ[i,(ys>y[0])&(ys<y[-1]),j]=True   # first->last: fills pockets along y
# fix bad columns: majority of 4-neighbours
bi,bj=np.where(bad)
for i,j in zip(bi,bj):
    nb=[occ[i+di,:,j+dj] for di,dj in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=i+di<len(xs) and 0<=j+dj<len(zs) and not bad[i+di,j+dj]]
    if nb: occ[i,:,j]=np.mean(nb,0)>0.5
np.savez_compressed('occ.npz',occ=occ,xs=xs,ys=ys,zs=zs)
print('occ',occ.shape,occ.sum()*S**3/1000,'cm3; bad cols',len(bi))
