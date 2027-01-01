# Trace an eye crease: picks -> ring frame -> bulb fit -> first valley bottom on raw height map (kink if no valley).
# python knight_eye_trace.py <picks.json> <out.json>, cwd holds ref.npz + eyelib.py
import numpy as np, json, sys
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.signal import medfilt
from matplotlib.path import Path
from eyelib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
PK=np.array(json.load(open(sys.argv[1]))); OUTF=sys.argv[2]
mid=PK.mean(0); V,F,Fl=load(mid,11); print('tris',len(Fl))
def poly(u,v,deg=6): return np.stack([(u/3)**i*(v/3)**j for i in range(deg+1) for j in range(deg+1-i)],-1)
out_dir=mid-V[np.linalg.norm(V-mid,axis=1)<30].mean(0)
X=PK.copy(); d=.02
ps=np.radians(np.arange(0,360,1.5))
for it in range(3):
    O=X.mean(0); N=np.linalg.svd(X-O)[2][2]; N=N*np.sign(N@out_dir)
    print(it,'ring normal',N.round(4),'plane dev',np.abs((X-O)@N).max().round(3))
    a,b=frame(N); q=X-O; ou,ov=q@a,q@b; cu,cv=ou.mean(),ov.mean()
    us=np.arange(cu-5,cu+5,d); vs=np.arange(cv-5,cv+5,d)
    H=hmap(V,Fl,O,N,a,b,us,vs); HH=np.nan_to_num(H,nan=-9)
    samp=lambda u,v: map_coordinates(HH,[(v-vs[0])/d,(u-us[0])/d],order=1)
    UU,VV=np.meshgrid(us,vs); PH=np.arctan2(VV-cv,UU-cu); RR=np.hypot(UU-cu,VV-cv)
    ph=np.arctan2(ov-cv,ou-cu); rr=np.hypot(ou-cu,ov-cv); o=np.argsort(ph)
    Rr=lambda p: np.interp(p,ph[o],rr[o],period=2*np.pi)
    mk=(RR<Rr(PH)-.35)&np.isfinite(H)
    A=poly(UU[mk]-cu,VV[mk]-cv); co=np.linalg.lstsq(A,H[mk],rcond=None)[0]
    res=H[mk]-A@co; print('  bulb fit rms',res.std().round(4),'max',np.abs(res).max().round(3))
    Fit=lambda u,v: poly(u-cu,v-cv)@co
    rs=np.arange(1.5,4.5,.01); r=[]
    for p in ps:
        u=cu+rs*np.cos(p); v=cv+rs*np.sin(p); h=samp(u,v); D=h-Fit(u,v)
        k=np.where(np.abs(D)>.05)[0]; rd=rs[k[0]] if len(k) else rs[-1]
        h2=gaussian_filter1d(h,3); g=np.gradient(h2,.01); c=np.gradient(g,.01)
        idx=np.where((rs>rd-.1)&(rs<rd+.4))[0]; jump=np.where((np.abs(np.diff(h))>.15)&(rs[:-1]>rd))[0]
        if len(jump): idx=idx[idx<jump[0]]
        fl=idx[g[idx]>-.03]
        r.append(rs[fl[0]] if len(fl) else rs[idx[np.argmax(c[idx])]])
    r=np.array(r); rm=medfilt(np.r_[r[-8:],r,r[:8]],5)[8:-8]
    Fk=np.fft.rfft(rm); Fk[36:]=0; rl=np.fft.irfft(Fk,len(rm)); print('  smooth dev max',np.abs(r-rl).max().round(3))
    Pu=cu+rl*np.cos(ps); Pv=cv+rl*np.sin(ps); h=samp(Pu,Pv)
    X=O+np.outer(Pu,a)+np.outer(Pv,b)+np.outer(h,N)
Q=PK-O; pu,pv=Q@a,Q@b
dist=np.array([np.min(np.hypot(Pu-x,Pv-y)) for x,y in zip(pu,pv)]); ins=Path(np.c_[Pu,Pv]).contains_points(np.c_[pu,pv])
sd=dist*np.where(ins,-1,1); print('picks signed dist (- inside)',np.round(sd,2)); print('mean',sd.mean().round(3))
print('r',rl.min().round(2),rl.max().round(2),'crease h',h.min().round(2),h.max().round(2),'size',np.ptp(Pu).round(2),np.ptp(Pv).round(2))
inside=Path(np.c_[Pu,Pv]).contains_points(np.c_[UU.ravel(),VV.ravel()]).reshape(UU.shape)
print('inside: max |H-bulb|',np.abs((HH-Fit(UU,VV))[inside]).max().round(3),'top',H[inside].max().round(2))
json.dump(dict(c0=O.tolist(),ax=N.tolist(),a=a.tolist(),b=b.tolist(),cu=float(cu),cv=float(cv),outline=np.c_[Pu,Pv].round(4).tolist(),crease_h=h.round(3).tolist(),
  note='crease ring in own plane frame, u,v,height along a,b,ax from c0. b points DOWN in world. Socket on ring, eye inset'),open(OUTF,'w'))
fig,A=plt.subplots(2,3,figsize=(16,10));A=A.ravel()
A[0].imshow(HH,origin='lower',extent=[us[0],us[-1],vs[0],vs[-1]],cmap='viridis',vmin=h.min()-.8,vmax=np.nanmax(H[inside]));A[0].plot(np.r_[Pu,Pu[0]],np.r_[Pv,Pv[0]],'k-',lw=.8);A[0].plot(pu,pv,'r.',ms=5)
for i,deg in enumerate((0,72,144,216,288)):
    p=np.radians(deg); t=np.arange(1.8,4.2,.01); u=cu+t*np.cos(p); v=cv+t*np.sin(p)
    A[i+1].plot(t,samp(u,v),'b');A[i+1].plot(t,Fit(u,v),'r:');A[i+1].axvline(np.interp(p,ps,rl,period=2*np.pi),color='k');A[i+1].set_title(str(deg));A[i+1].set_aspect('equal');A[i+1].set_ylim(h.min()-1,h.max()+1.5)
plt.savefig('eyeL_s.png',dpi=65,bbox_inches='tight')
