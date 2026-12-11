"""Front-view face raster (0.05 mm) + raw texture preview -> Work/tripo_color_front.npz. After tripo_color_dump.py, before tripo_color_labels.py. python -I, project folder."""
import numpy as np
from PIL import Image
W="Work/"; d=np.load(W+"tripo_color_in.npz"); V,T,UV=d["V"],d["T"],d["UV"]; X=np.load(W+"tripo_tex.npy")
h,w=X.shape[:2]
uv=UV.mean(1); C=X[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
P=V[T]; cen=P.mean(1); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(N,axis=1)/2; N/= (2*A[:,None]+1e-12)
print("edge med",np.median(np.linalg.norm(P[:,1]-P[:,0],axis=1)),"area",A.sum(), "back area",A[(cen[:,1]>-69.05)].sum())
# face raster front view, 0.05mm
px=0.05; x0,z1=37.5,179.0; H,Wd=int(91.5/px),int(88.6/px); Z=np.full(H*Wd,1e9); I=np.full(H*Wd,-1)
f=np.where(N[:,1]<0)[0]
rng=[(a,b) for a in np.linspace(0,1,6) for b in np.linspace(0,1,6) if a+b<=1.0001]
ii=[];
for a,b in rng:
    q=P[f,0]*(1-a-b)+P[f,1]*a+P[f,2]*b
    c=((q[:,0]-x0)/px).astype(int); r=((z1-q[:,2])/px).astype(int); k=r*Wd+c; y=q[:,1]
    o=np.argsort(-y); k2,y2,f2=k[o],y[o],f[o]           # last write = front-most
    tmpz=np.full(H*Wd,1e9); tmpi=np.full(H*Wd,-1); tmpz[k2]=y2; tmpi[k2]=f2
    m=tmpz<Z; Z[m]=tmpz[m]; I[m]=tmpi[m]
I=I.reshape(H,Wd); np.savez(W+"tripo_color_front.npz",I=I,Z=Z.reshape(H,Wd),C=C,px=px,x0=x0,z1=z1)
im=np.full((H,Wd,3),255,'u1'); im[I>=0]=C[I[I>=0]]
Image.fromarray(im).save("Renders/2026-12-09_elf-colours/raw_tex_front.png"); print(im.shape,(I>=0).mean())
