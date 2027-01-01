import numpy as np, sys, imageio.v2 as iio
from scipy import ndimage
f=np.load('field_0.3.npz'); ins=f['inside']; dA=f['dA']; dB=f['dB']; lo=f['lo']; h=float(f['h'])
U=np.load('U.npy')
for c in [float(a) for a in sys.argv[1].split(',')]:
    H=ins&(U>c); lab,n=ndimage.label(H); cnt=np.bincount(lab.ravel()); cnt[0]=0; big=cnt.argmax(); R=lab==big
    P=lo+h*np.argwhere(R)
    bd=ndimage.binary_dilation(R)&ins&~R
    print('c',c,'vol',round(R.sum()*h**3),'comps',n,'2nd',np.sort(cnt)[-2]*h**3,'bbox',P.min(0).round(1),P.max(0).round(1),'hood wall p1/5/50',np.percentile(dB[bd],[1,5,50]).round(2))
    for ax,val in [('z',120),('x',202),('y',10),('z',140),('z',105)]:
        a={'x':0,'y':1,'z':2}[ax]; i=int(round((val-lo[a])/h)); sl=lambda M: np.take(M,i,axis=a)
        I=np.zeros(sl(ins).shape+(3,),np.uint8)+30; I[sl(ins)]=(120,120,120); I[sl(R)]=(230,180,60)
        I[sl(dA)<0.25]=(255,0,0); I[sl(dB)<0.25]=(0,120,255)
        I=np.flipud(np.swapaxes(I,0,1)); I=np.repeat(np.repeat(I,2,0),2,1); iio.imwrite(f'h{c}_{ax}{val}.png',I)
    np.save('R_%g.npy'%c,R)
