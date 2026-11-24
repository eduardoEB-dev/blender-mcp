# smooth head cap rings. args: ZC ZTOP R SPACING
# outline = convex hull of section @ZC (bridges ear sockets/eye pockets), opened r=8, taper from hull@ZC-6
import numpy as np, sys
from shapely.geometry import Polygon
from sections import loops
ZC,ZTOP,R,SP=map(float,sys.argv[1:5])
def hull(z): return Polygon(max(loops(z),key=len)[:,:2]).convex_hull.buffer(-8,64).buffer(8,64)
def pts(poly,n):
    ext=poly.exterior; return np.array([ext.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n,endpoint=False)])
def ray_hit(Q,n,L):
    A=L; B=np.roll(L,-1,0); out=np.full(len(Q),np.nan); e=B-A
    for i,(q,d) in enumerate(zip(Q,n)):
        den=d[0]*e[:,1]-d[1]*e[:,0]; den=np.where(den==0,1e-12,den); w=A-q
        t=(w[:,0]*e[:,1]-w[:,1]*e[:,0])/den; u=(w[:,0]*d[1]-w[:,1]*d[0])/den
        ok=(u>=0)&(u<=1)
        if ok.any(): out[i]=t[ok][np.argmin(np.abs(t[ok]))]
    return out
H0=hull(ZC); N=int(round(H0.length/SP)); Q=pts(H0,N)
HARM=int(sys.argv[5]) if len(sys.argv)>5 else 10
kk=np.fft.fftfreq(N,1/N); Fq=np.fft.fft(Q[:,0]+1j*Q[:,1]); Fq[abs(kk)>HARM]=0; c=np.fft.ifft(Fq); Q=np.c_[c.real,c.imag]
if np.sum(Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1])<0: Q=Q[::-1]
T=np.roll(Q,-1,0)-np.roll(Q,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; n=np.c_[T[:,1],-T[:,0]]
Hb=pts(hull(ZC-6),2000); a=-ray_hit(Q,n,Hb)/6
k=np.fft.fftfreq(N,1/N); a=np.real(np.fft.ifft(np.where(abs(k)>8,0,np.fft.fft(a))))
d1=np.gradient(Q,axis=0); d2=np.gradient(d1,axis=0); cu=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3
print('min radius',(1/abs(cu).max()).round(1),'concave',int((cu<0).sum()),'dev from hull',np.nanmax(abs(ray_hit(Q,n,pts(H0,3000)))).round(2))
print('N',N,'slope min/med/max',a.min().round(2),np.median(a).round(2),a.max().round(2))
zf=ZTOP-R
zs=list(np.arange(ZC+0.5,zf-0.75,SP))+[zf]+[zf+R*np.sin(t) for t in np.linspace(0,np.pi/2,13)[1:]]
rings=[]
for j,z in enumerate(zs):
    L=max(loops(z),key=len)[:,:2]
    ez=ray_hit(Q,n,L); far=np.isnan(ez)|(abs(ez-a*(z-ZC))>0.8)
    w=np.clip((z-ZC-0.5)/2.5,0,1); w=w*w*(3-2*w)
    ez=np.where(far,a*(z-ZC),ez)
    o=0 if z<=zf else R-np.sqrt(max(R*R-(z-zf)**2,0))
    off=(1-w)*ez+w*a*(z-ZC)-o
    rings.append(np.c_[Q+n*off[:,None],np.full(N,z)])
    if j==0: print('ring0 follows exact on',int((~far).sum()),'/',N)
rings=np.array(rings); np.savez('cap.npz',rings=rings,ZC=ZC)
print('rings',rings.shape,[round(z,2) for z in zs])
