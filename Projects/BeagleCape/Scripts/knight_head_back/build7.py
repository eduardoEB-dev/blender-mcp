import numpy as np, time
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
exec(open('vox.py').read())
T0=time.time()
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']; to_s=lambda P: s_*P@R_.T+T_
g=np.load('grid1.npz'); o,h=g['o'],float(g['h']); shape=g['inD'].shape
f2=np.load('fields2.npz'); Dd=f2['Dd']
def edt_sdf(m): return (ndi.distance_transform_edt(~m)-ndi.distance_transform_edt(m))*h
# fill eye/brow sockets: union with parts
for n in ('Clean_Eye_L','Clean_Eye_R','Clean_Brow_L','Clean_Brow_R'):
    p=np.load(f'part_{n}.npz'); pv=to_s(p['v']); ins=parity_inside(pv,p['t'],o,h,shape)
    sd=edt_sdf(ins); bm=np.abs(sd)<3; P,_=surf_samples(pv,p['t'],0.05)
    dd,_=cKDTree(P).query(o+h*np.argwhere(bm),workers=-1); sd[bm]=np.where(ins[bm],-dd,dd)
    Dd=np.minimum(Dd,sd.astype(np.float32)); print(n,ins.sum())
sh=np.load('shfit.npz'); c0,tab,Tg,Pg=sh['c0'],sh['tab'],sh['T'],sh['Ph']
I=np.indices(shape).reshape(3,-1).T; Ds=np.empty(len(I),np.float32)
for c in range(0,len(I),4_000_000):
    X=o+h*I[c:c+4_000_000]; d=X-c0; r=np.linalg.norm(d,axis=1)+1e-9
    th=np.arccos(np.clip(d[:,2]/r,-1,1)); ph=np.arctan2(d[:,1],d[:,0])
    Ds[c:c+4_000_000]=r-ndi.map_coordinates(tab,np.c_[th/np.pi*(len(Tg)-1),(ph+np.pi)/(2*np.pi)*(len(Pg)-1)].T,order=1,mode='nearest')
Ds=Ds.reshape(shape); del I
# S with ear seats counted as missing (red)
D=np.load('clean_head.npz'); Dv=to_s(D['v']); Dt=D['t']; cc=Dv[Dt].mean(1)
red=(np.load('dist_prehood.npy')<0.3)|(np.load('dist_ears.npy')<1.5); skin=~red
need=(np.abs(Dd)<14)|(np.abs(Ds)<40)|(Dd<0)|(Ds<0)
X=(o+h*np.argwhere(need)).astype(np.float32)
dr,_=cKDTree(cc[red]).query(X,workers=-1); dk,_=cKDTree(cc[skin]).query(X,workers=-1)
S0=np.full(shape,100.,np.float32); S0[need]=dk-dr; S=ndi.gaussian_filter(S0,3.0); print('S',time.time()-T0)
P,_=surf_samples(Dv,Dt[skin],0.5); Sp=ndi.map_coordinates(S,((P-o)/h).T,order=1)
seam=P[(Sp>-8.5)&(Sp<-7.5)]; di_=-ndi.map_coordinates(Ds,((seam-o)/h).T,order=1)
keep=[];tr=cKDTree(seam);taken=np.zeros(len(seam),bool)
for i in range(len(seam)):
    if taken[i]: continue
    keep.append(i); taken[tr.query_ball_point(seam[i],1.0)]=True
sp=seam[keep].astype(np.float32); di=di_[keep].astype(np.float32); print('seam',len(sp),np.percentile(di,[0,50,100]).round(1))
sel=np.abs(Ds)<32; Xs=(o+h*np.argwhere(sel)).astype(np.float32)
acc=np.zeros(len(Xs),np.float32); ws=np.zeros(len(Xs),np.float32)
for c in range(0,len(Xs),200000):
    d2=((Xs[c:c+200000,None,:]-sp[None])**2).sum(2); d2-=d2.min(1,keepdims=True)
    w=np.exp(-d2/(2*10.0**2)); acc[c:c+200000]=w@di; ws[c:c+200000]=w.sum(1)
DL=np.zeros(shape,np.float32); DL[sel]=acc/np.maximum(ws,1e-6)
def sstep(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
gdec=np.exp(-(np.maximum(S,0)/20.)**2); wb=sstep(-11,-4,S)
F=((1-wb)*Dd+wb*(Ds+DL*gdec)).astype(np.float32)
np.savez_compressed('fields7.npz',F=F,o=o,h=h)
print('done',time.time()-T0)
