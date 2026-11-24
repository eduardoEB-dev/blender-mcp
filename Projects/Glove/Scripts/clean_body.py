"""Option C step 1: fill all lace areas out of Hf/Hb (biharmonic) -> maps_clean.npz, GloveFront_Clean_raw.stl, GloveBack_Clean_raw.stl."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni, sparse as sp
from scipy.sparse.linalg import spsolve
from laces import FRONT, BACK
from lace_paths import TOP, RIGHT, LOWER, CREASE, BED, FILL
import mesh
d=np.load('maps.npz'); L=np.load('laces.npz'); G=.1; X0,Z0=-47.,-1.
def corridor(shape,strokes,pad):
    im=Image.new('L',(shape[1],shape[0]),0); D=ImageDraw.Draw(im)
    for pts,wd in strokes:
        D.line([((x-X0)/G,(z-Z0)/G) for x,z in pts],fill=255,width=int((wd+pad)/G))
        for x,z in (pts[0],pts[-1]):
            r=(wd+pad)/2/G; px,pz=(x-X0)/G,(z-Z0)/G; D.ellipse([px-r,pz-r,px+r,pz+r],fill=255)
    return np.asarray(im)>0
# right flank: Meshy crease is cracked + stepped under the dash row, rebuild as one block
FLANK=[(36,64),(41.5,60),(42,50),(40,40),(36.5,30),(31,20),(24,13),(15,20),(16,27),(19.8,34),(20.6,44),(24.6,49),(31,62)]
def poly(shape,pts):
    im=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([((x-X0)/G,(z-Z0)/G) for x,z in pts],fill=255)
    return np.asarray(im)>0
def soften(H,M,keep,sig=3):
    w=ni.gaussian_filter(M*1.,sig)+1e-6; b=ni.gaussian_filter(H*M,sig)/w
    t=np.clip(ni.distance_transform_edt(~keep)*G/1.,0,1)*np.clip(ni.distance_transform_edt(M)*G/1.,0,1)
    return np.where(M,H*(1-t)+b*t,H).astype('f4')
# thumb hollow (user flagged 2026-11-04): ~1.4 deep dip across thumb band, rebuilt as one block. Ellipse = center, semi axes, tilt deg
HOLLOW=(-33.5,41,12.5,7.8,70)
STRIP=(-8.2,70.5,12.5,4.8,83)   # old ridge + scallops flattened (user 2026-11-06), bump rebuilt as BED under Index_strip
def fair(H,M,keep,ell,ring=1.5):
    cx,cz,a,b,ang=ell; yy,xx=np.mgrid[0:H.shape[0],0:H.shape[1]]; dx,dz=(xx+.5)*G+X0-cx,(yy+.5)*G+Z0-cz
    t=np.radians(ang); u=(dx*np.cos(t)+dz*np.sin(t))/a; v=(-dx*np.sin(t)+dz*np.cos(t))/b
    hole=(u*u+v*v<1)&M&~keep
    R,C=np.where(ni.binary_dilation(hole,iterations=4)); r0,r1,c0,c1=R.min(),R.max()+1,C.min(),C.max()+1
    s=(ni.gaussian_filter(H*M,3)/(ni.gaussian_filter(M*1.,3)+1e-6))[r0:r1,c0:c1].astype(float); hc=hole[r0:r1,c0:c1]; n=s.size; ix=np.arange(n).reshape(s.shape)
    rows=[];cols=[];vals=[]
    for ia,ib in ((ix[:-1,:],ix[1:,:]),(ix[:,:-1],ix[:,1:])):
        ia,ib=ia.ravel(),ib.ravel(); rows+=[ia,ib,ia,ib]; cols+=[ib,ia,ia,ib]; vals+=[np.ones(ia.size),np.ones(ia.size),-np.ones(ia.size),-np.ones(ia.size)]
    Lp=sp.coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr()
    B=(Lp.T@Lp).tocsr(); U1=hc.ravel(); K=~U1; print('hollow unknowns',U1.sum())
    w=s.copy().ravel(); w[U1]=spsolve(B[U1][:,U1].tocsc(),-B[U1][:,K]@w[K])
    out=H.copy(); e=np.clip(ni.distance_transform_edt(hole)*G/ring,0,1); e=e*e*(3-2*e)   # ramp over ring so no seam
    out[r0:r1,c0:c1]=H[r0:r1,c0:c1]*(1-e[r0:r1,c0:c1])+w.reshape(s.shape)*e[r0:r1,c0:c1]
    return out.astype('f4')
def fill(H,M,lace,strokes,keep,ST=2,extra=None):
    e=np.clip(ni.distance_transform_edt(M)*G/2.5,1e-3,1); sq=np.sqrt(1-(1-e)**2)
    U=.8+(H-.8)/np.maximum(sq,.25)          # undo edge rounding so rim cells can be solved
    hole=(ni.binary_dilation(lace,iterations=12)|corridor(H.shape,strokes,2.))&M&~keep
    if extra is not None: hole|=extra&M&~keep
    hole=ni.gaussian_filter(hole.astype(float),6)>.5; hole&=M&~keep
    u=U[::ST,::ST].astype(float); dom=M[::ST,::ST]&~keep[::ST,::ST]; unk=hole[::ST,::ST]&dom
    idx=-np.ones(u.shape,int); idx[dom]=np.arange(dom.sum()); n=dom.sum()
    rows,cols,vals=[],[],[]; r,c=np.where(dom); me=idx[r,c]
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        ra,cb=r+a,c+b; ok=(ra>=0)&(ra<u.shape[0])&(cb>=0)&(cb<u.shape[1]); ok[ok]=idx[ra[ok],cb[ok]]>=0
        rows+=[me[ok],me[ok]]; cols+=[idx[ra[ok],cb[ok]],me[ok]]; vals+=[np.ones(ok.sum()),-np.ones(ok.sum())]
    Lp=sp.coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr()
    B=(Lp.T@Lp).tocsr(); U1=unk[dom]; K=~U1; print('unknowns',U1.sum())
    x=spsolve(B[U1][:,U1].tocsc(),-B[U1][:,K]@u[dom][K])
    v=u.copy(); v[unk]=x
    up=ni.zoom(v,ST,order=1)
    up=np.pad(up,((0,max(0,H.shape[0]-up.shape[0])),(0,max(0,H.shape[1]-up.shape[1]))),mode='edge')[:H.shape[0],:H.shape[1]]
    w=np.clip(ni.distance_transform_edt(hole)*G/.5,0,1)
    out=H*(1-w)+(.8+(up-.8)*sq)*w
    return out.astype('f4'),hole
Hf,Mf,Hb,Mb=d['Hf'],d['Mf'],d['Hb'],d['Mb']
yy,xx=np.mgrid[0:Hf.shape[0],0:Hf.shape[1]]; X=(xx+.5)*G+X0; Z=(yy+.5)*G+Z0
ring=np.hypot(X,Z-94.75)<7.6
keepf=ni.binary_dilation(d['pocket'],iterations=25)|ring
sf=FRONT+FILL+[(p,w) for _,p,w,_ in TOP+RIGHT+LOWER]
Cf,hf=fill(Hf,Mf,L['lf']|np.load('lace_mask.npz')['L'],sf,keepf)
# flank: keep Meshy roll shape, low-pass out cracks + steps
ok=Mf&~keepf; low=ni.gaussian_filter(Cf*ok,25)/(ni.gaussian_filter(ok*1.,25)+1e-6)
wf=ni.gaussian_filter((poly(Hf.shape,FLANK)&ok).astype(float),10)*ok
Cf=(Cf*(1-wf)+low*wf).astype('f4')
Cb,hb=fill(Hb,Mb,L['lb'],BACK,np.zeros_like(Mb))
for pts,dp,sg in CREASE:   # sink dash rows into a valley
    im=Image.new('L',(Hf.shape[1],Hf.shape[0]),255); ImageDraw.Draw(im).line([((x-X0)/G,(z-Z0)/G) for x,z in pts],fill=0,width=3)
    r=ni.distance_transform_edt(np.asarray(im)>0)*G; Cf=(Cf-dp*np.exp(-.5*(r/sg)**2)*(~keepf)).astype('f4')
_k=10.5; Cf=np.where(hf&(Cf>_k),_k+1.5*np.tanh((Cf-_k)/1.5),Cf).astype('f4')   # fill overshoot: roll off, no flat clip
Cf=fair(fair(Cf,Mf,keepf,HOLLOW),Mf,keepf,STRIP)
for pts,ht,sg in BED:   # raised bed under lace, flat top
    im=Image.new('L',(Hf.shape[1],Hf.shape[0]),255); ImageDraw.Draw(im).line([((x-X0)/G,(z-Z0)/G) for x,z in pts],fill=0,width=3)
    r=ni.distance_transform_edt(np.asarray(im)>0)*G; Cf=(Cf+ht*np.exp(-(r/sg)**4)*(~keepf)).astype('f4')
Cf=soften(Cf,Mf,keepf); Cb=soften(Cb,Mb,np.zeros_like(Mb))
Cf=np.clip(Cf,.8,14); Cb=np.clip(Cb,.8,6)
np.savez_compressed('maps_clean.npz',Hf=Cf,Hb=Cb,hf=hf,hb=hb)
mesh.solid(Cf,Mf,d['Bot'],-1,'../STL/GloveFront_Clean_raw.stl')
mesh.solid(Cb,Mb,d['Bot'],1,'../STL/GloveBack_Clean_raw.stl')
print('filled mm2',hf.sum()/100,hb.sum()/100,'total depth max',(Cf+Cb)[Mf&Mb].max())
