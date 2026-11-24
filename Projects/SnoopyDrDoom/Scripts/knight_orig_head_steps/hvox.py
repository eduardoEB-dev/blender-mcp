# voxel fields for head/hood split. out: hf.npz (Occ, dHood, dHead, dIn)
import numpy as np, sys
from scipy import ndimage as ndi
S=sys.argv[1]+'/'; H=0.3
d=np.load(S+'orig.npz'); V,F=d['v'],d['t']; lab=np.load(S+'flab.npy'); HEAD=1
lo=np.array([158.,-36.,86.])+np.array([.0173,.0291,.0037]); hi=np.array([247.,53.,163.]); shape=np.ceil((hi-lo)/H).astype(int); print('grid',shape)
P=V[F]
def parity():
    acc=np.zeros(shape,np.int32)
    x0=np.ceil((P[:,:,0].min(1)-lo[0])/H).astype(int); x1=np.floor((P[:,:,0].max(1)-lo[0])/H).astype(int)
    y0=np.ceil((P[:,:,1].min(1)-lo[1])/H).astype(int); y1=np.floor((P[:,:,1].max(1)-lo[1])/H).astype(int)
    keep=(x1>=0)&(x0<shape[0])&(y1>=0)&(y0<shape[1])&(x1>=x0)&(y1>=y0)
    for t in np.nonzero(keep)[0]:
        a,b,c=P[t]
        xs=np.arange(max(x0[t],0),min(x1[t],shape[0]-1)+1); ys=np.arange(max(y0[t],0),min(y1[t],shape[1]-1)+1)
        X,Y=np.meshgrid(lo[0]+xs*H,lo[1]+ys*H,indexing='ij')
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-12: continue
        l1=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den; l2=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den; l3=1-l1-l2
        m=(l1>=0)&(l2>=0)&(l3>=0)
        if not m.any(): continue
        Z=l1*a[2]+l2*b[2]+l3*c[2]; zi=np.ceil((Z[m]-lo[2])/H).astype(int); xi,yi=np.meshgrid(xs,ys,indexing='ij')
        ok=zi<shape[2]; np.add.at(acc,(xi[m][ok],yi[m][ok],np.clip(zi[ok],0,None)),1)
    return (np.cumsum(acc,2)%2).astype(bool)
def surf(mask):
    out=np.zeros(shape,bool)
    for t in np.nonzero(mask)[0]:
        a,b,c=P[t]; L=max(np.linalg.norm(b-a),np.linalg.norm(c-a),np.linalg.norm(c-b)); n=int(np.ceil(L/(H*0.5)))+1
        u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); k=(u+v)<=1; u,v=u[k],v[k]
        q=a+np.outer(u,b-a)+np.outer(v,c-a); i=np.round((q-lo)/H).astype(int)
        ok=np.all((i>=0)&(i<shape),1); out[tuple(i[ok].T)]=True
    return out
inbox=np.all((P.max(1)>lo-2)&(P.min(1)<hi+2),1)
Occ=parity(); print('occ',Occ.sum())
Sh=surf(inbox&(lab!=HEAD)); Sf=surf(inbox&(lab==HEAD)); print('surf',Sh.sum(),Sf.sum())
dHood=ndi.distance_transform_edt(~Sh).astype(np.float32)*H
dHead=ndi.distance_transform_edt(~Sf).astype(np.float32)*H
dIn=ndi.distance_transform_edt(Occ).astype(np.float32)*H
np.savez(S+'hf.npz',Occ=Occ,dHood=dHood,dHead=dHead,dIn=dIn,lo=lo,H=H)
