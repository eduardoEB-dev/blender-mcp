# Trace a brow crease: flood convex area out to the valley on a height map, walk each outline point to the raw valley.
# python knight_brow_trace.py <picks.json> <out.json> <seedu> <seedv>, cwd holds ref.npz + eyelib.py
import numpy as np, json, sys
from eyelib import *
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, label, binary_fill_holes, binary_opening
from matplotlib.path import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
PK=np.array(json.load(open(sys.argv[1]))); OUTF=sys.argv[2]; SEED=(float(sys.argv[3]),float(sys.argv[4]))
m0=PK.mean(0); V,F,Fl=load(m0,16)
o_dir=m0-V[np.linalg.norm(V-m0,axis=1)<35].mean(0)
X=PK.copy(); d=.03; N=None
for it in range(2):
    m=X.mean(0); N=np.linalg.svd(X-m)[2][2]; N=N*np.sign(N@o_dir)
    print(it,'N',N.round(4),'plane dev',np.abs((X-m)@N).max().round(2))
    a,b=frame(N); q=PK-m; pu,pv=q@a,q@b
    us=np.arange(pu.min()-2.5,pu.max()+2.5,d); vs=np.arange(pv.min()-2.5,pv.max()+2.5,d)
    H=hmap(V,Fl,m,N,a,b,us,vs); HH=np.nan_to_num(H,nan=-9)
    samp=lambda u,v: map_coordinates(HH,[(v-vs[0])/d,(u-us[0])/d],order=1)
    Hs=gaussian_filter(HH,.6); gy,gx=np.gradient(Hs,d); L=np.gradient(gx,d,axis=1)+np.gradient(gy,d,axis=0)
    lb,n=label(L<3.0); UU,VV=np.meshgrid(us,vs)
    if it==0: su,sv=SEED
    else: su,sv=(ou.mean(),ov.mean())
    ks=lb[int((sv-vs[0])/d),int((su-us[0])/d)]; assert ks>0
    R=binary_fill_holes(binary_opening(lb==ks,iterations=3))
    lb2,_=label(R); R=lb2==lb2[int((sv-vs[0])/d),int((su-us[0])/d)]
    print('  region area',R.sum()*d*d,'u',UU[R].min().round(2),UU[R].max().round(2))
    fig0=plt.figure(); cs=plt.contour(UU,VV,R.astype(float),[.5]); plt.close(fig0)
    seg=max(cs.allsegs[0],key=len)
    # uniform 0.1 spacing, light smooth
    if np.allclose(seg[0],seg[-1]): seg=seg[:-1]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[seg,seg[:1]],axis=0).T))]; n=int(s[-1]/.1); t=np.linspace(0,s[-1],n,endpoint=False)
    sg=np.r_[seg,seg[:1]]; P=np.c_[np.interp(t,s,sg[:,0]),np.interp(t,s,sg[:,1])]
    P=np.c_[[gaussian_filter1d(P[:,i],3,mode='wrap') for i in (0,1)]].T
    A2=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])
    T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]
    Nn=np.c_[T[:,1],-T[:,0]]*np.sign(A2)    # outward
    w=np.arange(-.25,.45,.01); out=[]
    for p,nn in zip(P,Nn):
        u=p[0]+w*nn[0]; v=p[1]+w*nn[1]; h=samp(u,v); h2=gaussian_filter1d(h,3); g=np.gradient(h2,.01); c=np.gradient(g,.01)
        k=np.where((w>-.15)&(w<.3))[0]
        out.append(w[k[np.argmax(c[k])]])
    out=gaussian_filter1d(np.array(out),2,mode='wrap'); print('  moved',out.min().round(2),out.max().round(2))
    Q=P+Nn*out[:,None]; Pu,Pv=Q[:,0],Q[:,1]; h=samp(Pu,Pv)
    X=m+np.outer(Pu,a)+np.outer(Pv,b)+np.outer(h,N); ou,ov=Pu,Pv; order=None
    if it==0:
        SEED=None
        su,sv=np.median(UU[R]),np.median(VV[R])
        # keep seed inside for next pass: use a pixel deep in the region
        from scipy.ndimage import distance_transform_edt as edt
        D=edt(R); jj=np.unravel_index(np.argmax(D),D.shape); SP=(UU[jj],VV[jj]);print('  width at widest',2*D.max()*d)
    if it==0:
    if it==0:
        # second pass seed
        ou=np.array([SP[0]]*3); ov=np.array([SP[1]]*3)
q=PK-m; pu,pv=q@a,q@b
dist=np.array([np.min(np.hypot(Pu-x,Pv-y)) for x,y in zip(pu,pv)]); ins=Path(np.c_[Pu,Pv]).contains_points(np.c_[pu,pv])
sd=dist*np.where(ins,-1,1); print('picks signed (- inside)',np.round(sd,2),'mean',sd.mean().round(3))
print('outline u',Pu.min().round(2),Pu.max().round(2),'v',Pv.min().round(2),Pv.max().round(2),'crease h',h.min().round(2),h.max().round(2))
inside=Path(np.c_[Pu,Pv]).contains_points(np.c_[UU.ravel(),VV.ravel()]).reshape(UU.shape)
print('dome top',H[inside].max().round(2))
E=json.load(open('eyel_final.json')); eo=np.array(E['outline']); E3=np.array(E['c0'])+np.outer(eo[:,0],E['a'])+np.outer(eo[:,1],E['b'])
eq=E3-m; eu,ev=eq@a,eq@b; E_uv=np.c_[eu,ev]
dmin=np.array([np.min(np.hypot(Pu-x,Pv-y)) for x,y in E_uv]); print('min gap brow ring to eye ring',dmin.min().round(3),'len with gap<0.3 mm',(dmin<.3).sum()*np.mean(np.hypot(*np.diff(E_uv,axis=0).T)).round(3))
overlap=Path(np.c_[Pu,Pv]).contains_points(E_uv); print('eye ring pts inside brow ring',overlap.sum())
json.dump(dict(c0=m.tolist(),ax=N.tolist(),a=a.tolist(),b=b.tolist(),cu=float(np.median(UU[R])),cv=float(np.median(VV[R])),outline=np.c_[Pu,Pv].round(4).tolist(),crease_h=h.round(3).tolist(),
  note='crease ring in own plane frame, u,v,height along a,b,ax from c0. b points DOWN in world. Socket on ring, part inset'),open(OUTF,'w'))
fig,A=plt.subplots(2,1,figsize=(16,10))
ext=[us[0],us[-1],vs[0],vs[-1]]
A[0].imshow(np.clip(L,-5,5),origin='lower',extent=ext,cmap='RdBu');A[1].imshow(HH,origin='lower',extent=ext,cmap='viridis',vmin=h.min()-.5,vmax=np.nanmax(H[inside]))
for x in A: x.plot(np.r_[Pu,Pu[0]],np.r_[Pv,Pv[0]],'k-',lw=.7);x.plot(pu,pv,'y.',ms=6);x.plot(eu,ev,'m-',lw=.7);x.set_aspect('equal');x.set_xlim(us[0],us[-1]);x.set_ylim(vs[0],vs[-1])
plt.savefig('brow_t.png',dpi=65,bbox_inches='tight')
