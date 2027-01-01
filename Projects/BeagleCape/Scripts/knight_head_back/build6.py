import numpy as np, time
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
exec(open('vox.py').read())
T0=time.time()
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']; to_s=lambda P: s_*P@R_.T+T_
g=np.load('grid1.npz'); o,h=g['o'],float(g['h']); shape=g['inD'].shape; inD=g['inD']
f2=np.load('fields2.npz'); Dd=f2['Dd']; S0=f2['S']
sh=np.load('shfit.npz'); c0,tab,Tg,Pg=sh['c0'],sh['tab'],sh['T'],sh['Ph']
def Dsh(X):
    d=X-c0; r=np.linalg.norm(d,axis=1)+1e-9
    th=np.arccos(np.clip(d[:,2]/r,-1,1)); ph=np.arctan2(d[:,1],d[:,0])
    rr=ndi.map_coordinates(tab,np.c_[th/np.pi*(len(Tg)-1),(ph+np.pi)/(2*np.pi)*(len(Pg)-1)].T,order=1,mode='nearest')
    return (r-rr).astype(np.float32)
import os
if os.path.exists('Ed.npy'): Ed=np.load('Ed.npy')
else:
    def edt_sdf(m): return (ndi.distance_transform_edt(~m)-ndi.distance_transform_edt(m))*h
    E=[np.load(f'Clean_Ear_{k}_Smooth.npz') for k in 'LR']
    Ev=np.r_[to_s(E[0]['v']),to_s(E[1]['v'])]; Et=np.r_[E[0]['t'],E[1]['t']+len(E[0]['v'])]
    inE=parity_inside(Ev,Et,o,h,shape); sd=edt_sdf(inE); bm=np.abs(sd)<3
    Pe,_=surf_samples(Ev,Et,0.12); dd,_=cKDTree(Pe).query(o+h*np.argwhere(bm),workers=-1)
    sd[bm]=np.where(inE[bm],-dd,dd); Ed=sd.astype(np.float32); np.save('Ed.npy',Ed)
print('Ed',time.time()-T0)
I=np.indices(shape).reshape(3,-1).T
Ds=np.empty(np.prod(shape),np.float32)
for c in range(0,len(I),4_000_000): Ds[c:c+4_000_000]=Dsh(o+h*I[c:c+4_000_000])
Ds=Ds.reshape(shape); del I; print('Ds',time.time()-T0)
D=np.load('clean_head.npz'); Dv=to_s(D['v']); Dt=D['t']
red=np.load('dist_prehood.npy')<0.3; ear=np.load('dist_ears.npy')<1.5; skin=~red&~ear
cc=Dv[Dt].mean(1)
miss=(S0>=99)&((np.abs(Ds)<40)|(Ds<0)); print('missing S voxels',miss.sum())
if miss.sum():
    Xm=(o+h*np.argwhere(miss)).astype(np.float32)
    dr,_=cKDTree(cc[red]).query(Xm,workers=-1); dk,_=cKDTree(cc[skin]).query(Xm,workers=-1)
    S0=S0.copy(); S0[miss]=dk-dr
    np.savez_compressed('fields2.npz',F=f2['F'],S=S0,Dd=Dd,o=o,h=h)
S=ndi.gaussian_filter(S0,3.0)
D=np.load('clean_head.npz'); Dv=to_s(D['v']); Dt=D['t']
red=np.load('dist_prehood.npy')<0.3; ear=np.load('dist_ears.npy')<1.5; skin=~red&~ear
P,_=surf_samples(Dv,Dt[skin],0.5)
Sp=ndi.map_coordinates(S,((P-o)/h).T,order=1)
seam=P[(Sp>-8.5)&(Sp<-7.5)]
delta_i=-ndi.map_coordinates(Ds,((seam-o)/h).T,order=1)
keep=[];tr=cKDTree(seam);taken=np.zeros(len(seam),bool)
for i in range(len(seam)):
    if taken[i]: continue
    keep.append(i); taken[tr.query_ball_point(seam[i],1.0)]=True
sp=seam[keep].astype(np.float32); di=delta_i[keep].astype(np.float32)
print('seam',len(sp),'delta pct',np.percentile(di,[0,5,50,95,100]).round(2))
sel=np.abs(Ds)<32; Xs=(o+h*np.argwhere(sel)).astype(np.float32)
acc=np.zeros(len(Xs),np.float32); ws=np.zeros(len(Xs),np.float32)
for c in range(0,len(Xs),200000):
    d2=((Xs[c:c+200000,None,:]-sp[None])**2).sum(2); d2-=d2.min(1,keepdims=True)
    w=np.exp(-d2/(2*10.0**2)); acc[c:c+200000]=w@di; ws[c:c+200000]=w.sum(1)
DL=np.zeros(shape,np.float32); DL[sel]=acc/np.maximum(ws,1e-6)
def sstep(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
gdec=np.exp(-(np.maximum(S,0)/20.)**2)
wb=sstep(-11,-4,S)
Fu=(1-wb)*Dd+wb*(Ds+DL*gdec)
Fu=np.maximum(Fu,-(Ed-0.118))
np.savez_compressed('fields6.npz',F=Fu.astype(np.float32),S=S,o=o,h=h,DLg=(DL*gdec).astype(np.float32),wb=wb.astype(np.float32),Ds=Ds,Ed=Ed)
print('done',time.time()-T0)
