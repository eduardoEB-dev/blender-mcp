"""Target surfaces for head top band (under brim) and hat bottom band (above brim). venv python, cwd = work folder with front/map.npz"""
import numpy as np
from scipy.interpolate import RBFInterpolator as RBF
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, binary_erosion as ero
m=np.load("front/map.npz"); T=np.degrees(m["TH"]); zh,hh=m["zh"],m["hh"]; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def fill(R):
    R=R.copy()
    for i in range(len(R)):
        k=np.isfinite(R[i]); R[i]=np.interp(np.arange(R.shape[1]),np.where(k)[0],R[i][k]) if k.sum()>3 else np.nan
    return R
# HAT: original wall + local offset taken above the damage
def low(R,a=.6,b=1.8):   # bottom rows hit the brim itself: continue the wall straight down
    R=R.copy(); k=(hh>=a)&(hh<=b)
    for i in range(len(R)):
        if np.isfinite(R[i][k]).sum()>5: q=k&np.isfinite(R[i]); R[i][hh<a]=np.polyval(np.polyfit(hh[q],R[i][q],1),hh[hh<a])
    return R
RG,RO=low(m["RG"],.5,1.5),low(m["RGO"]); s=(T>=234)&(T<=383); RGf=fill(RG); ROs=RO.copy(); ROs[s]=G(fill(RO)[s],(3,3),mode="nearest"); d=np.nanmedian((RG-RO)[:,(hh>4.5)&(hh<6.5)],1); d[~np.isfinite(d)]=0; d[s]=G1(d[s],8)
w=(1-ss((hh[None]-3.5)/3))*(ss((T-237)/16)*(1-ss((T-360)/18)))[:,None]; H=RGf*(1-w)+(ROs+d[:,None])*w
c=(H-RGf)[(T>237)&(T<379)]; print("hat moved mm p50/p95/max",np.nanpercentile(np.abs(c),[50,95,100]).round(2))
# HEAD: thin-plate fill of (head - original) from the clean rows
RH,RO=m["RH"],m["RO"]; q=(T>=217)&(T<=344.5); RO=RO.copy(); b0=np.argmin(np.abs(zh-261.2))
for i in range(len(RO)):   # rays that hit cuff lip / ear instead of the head wall
    k=(zh>261.2)&(np.abs(RO[i]-RO[i,b0])>1.6); j=np.where(k)[0]
    if len(j): e=max(j[0]-3,b0-20); u=slice(e-25,e); RO[i,e:]=np.polyval(np.polyfit(zh[u],RO[i,u],1),zh[e:])
def ext(R,x,a,b):          # continue along theta outside a..b
    R=R.copy()
    for j in range(R.shape[1]):
        for e,o in((b,x>b),(a,x<a)):
            k=(np.abs(x-e)<6)&(x<=b)&(x>=a)&np.isfinite(R[:,j])
            if k.sum()>5: R[o&(np.abs(x-e)<8),j]=np.polyval(np.polyfit(x[k]-e,R[k,j],1),x[o&(np.abs(x-e)<8)]-e)
    return R
RO=ext(fill(RO),T,232.5,339.5); RO[T<232.5]=RO[np.argmin(np.abs(T-232.5))]
Ro=G(fill(RO)[q],(4,4),mode="nearest"); D=RH[q]-Ro; t=T[q]; g=np.abs(np.gradient(RH[q],axis=1)/.1)
med=G1(np.nanmedian(np.where((zh>261.4)&(zh<262.2),D,np.nan),1),6); ok=np.isfinite(D)&(np.abs(D-med[:,None])<1.2)&(g<.9)&(zh>252)&(zh<262.3); ok=ero(ok,iterations=3)&(t[:,None]>229.5)&(t[:,None]<341.5)
X,Y=np.meshgrid(t*.9,zh,indexing="ij"); I=np.argwhere(ok)[::7]; P=np.stack([X[I[:,0],I[:,1]],Y[I[:,0],I[:,1]]],1); print("fit pts",len(P)); f=RBF(P,D[I[:,0],I[:,1]],smoothing=3.,neighbors=250); Q=(zh>260.5); E=f(np.stack([X[:,Q].ravel(),Y[:,Q].ravel()],1)).reshape(-1,Q.sum())
Hd=fill(ext(np.where(T[:,None]>343.6,np.nan,RH),T,200,343.2))[q]; F=Ro[:,Q]+E; zq=zh[Q]
# left end: straight continuation of the head's own slope, blended into the fill at 230..233
kk=(zh>260.4)&(zh<262.3); L=np.array([np.polyfit(zh[kk]-262,Hd[i,kk],1) for i in range(len(t))]); L=G1(L,3,axis=0); LL=L[:,1:]+L[:,:1]*(zq[None]-262); u=ss((t-230)/3)[:,None]; F=np.where(t[:,None]<234,LL*(1-u)+F*u,F)
bs=np.array([np.polyval(np.polyfit(zq,r,1),zq) for r in F]); F=bs+G(F-bs,(5,5),mode="nearest")
w=ss((zq[None]-261.5)/1.)*ss((t-218)/6)[:,None]; N=Hd.copy(); N[:,Q]=Hd[:,Q]*(1-w)+F*w
k=(zh>262.5)&(zh<264.8); a=np.abs(N-RH[q])[:,k]; print("head moved mm p50/p95/max",np.nanpercentile(a,[50,95,100]).round(2),"seam 262-262.5",np.nanpercentile(np.abs(F-Hd[:,Q])[:,(zh[Q]>262)&(zh[Q]<262.5)],[50,95,100]).round(3))
np.savez("front/shape.npz",T=T,hh=hh,hat=H,t=t,zh=zh,head=N)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
F,A=p.subplots(4,1,figsize=(24,18))
for x,(R,tt,yy) in zip(A,((N,t,zh),(np.gradient(N,axis=1)/.1,t,zh),(H,T,hh),(np.gradient(H,axis=1)/.1,T,hh))): u=x.pcolormesh(tt,yy,R.T,cmap="jet",vmin=np.nanpercentile(R,3),vmax=np.nanpercentile(R,97)); F.colorbar(u,ax=x)
A[1].collections[0].set_clim(-1,.5);A[0].set_ylim(260,265);A[1].set_ylim(260,265); p.tight_layout(); p.savefig("front/shape.png",dpi=50)
