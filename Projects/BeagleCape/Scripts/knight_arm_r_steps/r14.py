import numpy as np,json,matplotlib
from scipy import ndimage as ni
matplotlib.use('Agg');import matplotlib.pyplot as plt
d=np.load('c6.npz');V=d['V'];F=d['F']
res=.25;x0,x1,y0,y1=-50,-8,-4,36;z0,z1=26,80
nx,ny=int((x1-x0)/res),int((y1-y0)/res);nz=int((z1-z0)/res);O=np.array([x0,y0,z0])
T=V[F];mn=T[:,:,:2].min(1);mx=T[:,:,:2].max(1);sel=(mx[:,0]>x0)&(mn[:,0]<x1)&(mx[:,1]>y0)&(mn[:,1]<y1);T=T[sel];print(len(T))
cols=[[] for _ in range(nx*ny)]
for t in T:
    a,b,e=t;ax,ay=a[0],a[1];d1=b-a;d2=e-a;den=d1[0]*d2[1]-d1[1]*d2[0]
    if abs(den)<1e-14:continue
    i0=max(int(np.ceil((min(a[0],b[0],e[0])-x0)/res-.5)),0);i1=min(int(np.floor((max(a[0],b[0],e[0])-x0)/res-.5)),nx-1)
    j0=max(int(np.ceil((min(a[1],b[1],e[1])-y0)/res-.5)),0);j1=min(int(np.floor((max(a[1],b[1],e[1])-y0)/res-.5)),ny-1)
    for i in range(i0,i1+1):
        px=x0+(i+.5)*res-ax
        for j in range(j0,j1+1):
            py=y0+(j+.5)*res-ay
            w1=(px*d2[1]-py*d2[0])/den;w2=(d1[0]*py-d1[1]*px)/den
            if w1>=0 and w2>=0 and w1+w2<=1: cols[i+j*nx].append(a[2]+w1*d1[2]+w2*d2[2])
zc=z0+(np.arange(nz)+.5)*res
G=np.zeros((nx,ny,nz),bool)
for j in range(ny):
    for i in range(nx):
        k=cols[i+j*nx]
        if len(k)>1: G[i,j]=np.searchsorted(np.sort(k),zc)%2==1
np.save('g6.npy',G)
seed=tuple(((np.array([-29,21,58.])-O)/res).astype(int));body=tuple(((np.array([-14,12,50.])-O)/res).astype(int));print(G[seed],G[body])
dist=ni.distance_transform_edt(G)*res
for t in (0,.25,.5,.75,1,1.25,1.5,2,2.5,3,3.5):
    l,nn=ni.label(dist>t);A=l==l[seed];w=np.where(A)
    print(t,nn,'same' if l[seed]==l[body] else 'SEP',round(A.sum()*res**3),(np.array([q.min() for q in w])*res+O).round(1),(np.array([q.max() for q in w])*res+O).round(1))
