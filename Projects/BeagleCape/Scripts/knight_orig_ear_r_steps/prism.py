import numpy as np
from scipy.spatial import ConvexHull
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
E=np.load('egg_u.npz')['V']; q=E-c; P2=np.c_[q@a,q@b]; H=q@n
hull=P2[ConvexHull(P2).vertices]
# resample hull dense
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[hull,hull[:1]],axis=0),axis=1))]; t=np.arange(0,L[-1],0.3)
hp=np.r_[hull,hull[:1]]; hx=np.interp(t,L,hp[:,0]); hy=np.interp(t,L,hp[:,1]); hull=np.c_[hx,hy]; m=len(hull)
h0,h1=-30.0,float(np.median(H))
V=np.r_[[c+p[0]*a+p[1]*b+h0*n for p in hull],[c+p[0]*a+p[1]*b+h1*n for p in hull]]
F=[]
for i in range(m):
    j=(i+1)%m; F+=[[i,j,m+j],[i,m+j,m+i]]
for i in range(1,m-1): F+=[[0,i+1,i],[m,m+i,m+i+1]]
np.savez('prism.npz',V=V,F=np.array(F)); print('hull pts',m,'egg h range',H.min().round(1),H.max().round(1),'mid',round(h1,1))
