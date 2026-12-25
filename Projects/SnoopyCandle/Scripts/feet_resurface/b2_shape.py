"""Step 12 (2/3): belly mask (without feet) + smooth target. venv python b2_shape.py sigma_mm"""
import sys,numpy as np
from scipy import ndimage as nd
from PIL import Image
SG=float(sys.argv[1]); f=np.load("belly.npz"); R,NN,DT,g,C=[f[k] for k in("R","NN","DT","g","C")]
U,V=np.meshgrid(g,g,indexing="ij"); ph=np.radians(np.hypot(U,V)); Zp=C[2]-R*np.cos(ph); ok=R>0; mm=np.radians(g[1]-g[0])*115
u,v=U/54,V/54; A=np.stack([(u**i*v**j) for i in range(11) for j in range(11-i)],-1)
ok&=Zp<70
m=ok&(Zp>37)&(NN>.88)&(DT>.4)
for t in(6,4,3,2,1.5,1.2,1,1,1,1):
    c=np.linalg.lstsq(A[m],R[m],rcond=1e-9)[0]; P=A@c; e=R-P; m=ok&(np.abs(e)<t)&(DT>.4)&(NN>.8); print("[ fit",t,m.sum(),"p50/95",np.percentile(np.abs(e[m]),[50,95]).round(3))
l,n=nd.label(nd.binary_opening(m,iterations=2)); s=np.bincount(l.ravel()); s[0]=0; m=np.isin(l,np.where(s>400)[0]); print("[ regions",sorted(s,reverse=True)[:6])
def gs(F): return nd.gaussian_filter(F,SG/mm)
T=P+gs(np.where(m,e,0))/np.maximum(gs(m.astype(float)),1e-6)
hl=nd.label(~m)[0]; hs=np.bincount(hl.ravel()); hs[0]=0; M=m|(np.isin(hl,np.where((hs>0)&(hs<700))[0])&(DT>.4)); print("[ filled gaps",(M&~m).sum(),sorted(hs[hs>0])[-6:]); R=np.where(M&~m,T,R); Zp=C[2]-R*np.cos(ph)
de=nd.distance_transform_edt(M)*mm
ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
w=ss((de-.6)/2.5)*ss((DT-.4)/2)*ss((60-Zp)/8)
ch=np.abs(T-R)[w>.99]; print("[ change p50/95/99/max",np.percentile(ch,[50,95,99,100]).round(3))
np.savez("belly_t.npz",R=R,T=T,w=w,g=g,C=C)
im=lambda F,a,b:np.uint8(np.clip((F-a)/(b-a),0,1)*255)[:,::-1].T
Image.fromarray(np.hstack([im(e,-3,3),im(m*1.,0,1),im(w,0,1),im((R-T)*(w>0),-.6,.6)])).resize((1732,433)).save("shape.png")
