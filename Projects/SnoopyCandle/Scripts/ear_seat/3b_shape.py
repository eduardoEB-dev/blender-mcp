# smooth outline + sealed skin field per ear (numpy/scipy)
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
from scipy.signal import savgol_filter as sg
from scipy.interpolate import RBFInterpolator
from matplotlib.path import Path
from scipy.spatial import cKDTree
f=np.load("ear/smp.npz"); sk=np.load("ear/skin.npz"); U,V=sk["U"],sk["V"]; PH,HH=f["PH"],f["HH"]; out={"U":U,"V":V}; fig,ax=p.subplots(2,4,figsize=(34,18))
M=7.; ZC={"EL":259.0,"ER":264.3}
for r,k in enumerate(("EL","ER")):
    fr=f[k+"_fr"]; N,cen,ex,ey=fr[:3],fr[4:7],fr[7:10],fr[10:13]; w=np.nanmedian(f[k+"_E"][:,(HH>1)&(HH<4)],1); P=np.stack([w*np.cos(PH),w*np.sin(PH)],1)
    vt=43.0 if k=="EL" else 44.0; i0=np.argmin(np.abs(PH-np.pi/2)); P=np.roll(P,-i0,0); P=P[P[:,1]<vt]        # open curve, tab end left out
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.arange(0,s[-1],.25); C=np.stack([np.interp(q,s,P[:,i]) for i in(0,1)],1); raw=C.copy(); W=2*int(13/.25)+1
    for _ in range(2): C=np.stack([sg(C[:,i],W,3,mode="interp") for i in(0,1)],1)
    d=cKDTree(C).query(raw)[0]; print(k,"outline moved mm p50/p95/max",np.percentile(d,[50,95,100]).round(3))
    tg=np.gradient(C,axis=0); th=np.unwrap(np.arctan2(tg[:,1],tg[:,0])); print("  turn rate max deg/mm",np.degrees(np.abs(np.gradient(sg(th,41,2),.25))).max().round(2))
    def ext(C,a,b): t=C[a]-C[b]; t/=np.linalg.norm(t); return C[a]+t*((62-C[a][1])/t[1])
    O=np.vstack([ext(C,0,12),C,ext(C,-1,-13)]); a2=.5*np.sum(O[:,0]*np.roll(O[:,1],-1)-np.roll(O[:,0],-1)*O[:,1]); O=O if a2>0 else O[::-1]
    UU,VV=np.meshgrid(U,V,indexing="ij"); G=np.stack([UU.ravel(),VV.ravel()],1)
    seg=np.vstack([O,O[:1]]); dn=np.concatenate([np.linspace(seg[i],seg[i+1],max(2,int(np.linalg.norm(seg[i+1]-seg[i])/.1))) for i in range(len(seg)-1)]); dist=cKDTree(dn).query(G)[0]; ins=Path(O).contains_points(G); sd=np.where(ins,-dist,dist).reshape(UU.shape)
    H=sk[k]; zz=cen[2]+ex[2]*UU+ey[2]*VV+N[2]*H; dh=np.nanmax([np.abs(H-np.roll(H,q,a)) for a in(0,1) for q in(1,-1)],0)
    ok=np.isfinite(H)&(sd>.8)&(sd<13)&(zz<ZC[k]+.3)&(dh<1.6)&(H>-25); 
    pk=np.argwhere(ok); pk=pk[(pk.sum(1)%2)==0]; wt=np.array([(U[i],V[j],H[i,j]) for i,j in pk]); print("  skin samples",len(wt))
    rb=RBFInterpolator(wt[:,:2],wt[:,2],kernel="thin_plate_spline",smoothing=60.,neighbors=None); T=rb(G).reshape(UU.shape); e=(T-H)[ok]; print("  skin fit resid p50/p95/max",np.percentile(np.abs(e),[50,95,100]).round(3))
    ss=lambda x:(lambda v:v*v*(3-2*v))(np.clip(x,0,1)); wgt=ss((M-sd)/3.)*ss((ZC[k]-zz)/1.5); wgt=np.where(sd<.8,1,wgt); Hn=np.where(np.isfinite(H)&(sd>=.8)&(dh<1.6),T*wgt+np.nan_to_num(H)*(1-wgt),T)
    out.update({k+"_O":O,k+"_T":T,k+"_Hn":Hn,k+"_sd":sd})
    ax[r,0].plot(*raw.T,"r",lw=1); ax[r,0].plot(*O.T,"k",lw=1); ax[r,0].set_aspect("equal"); ax[r,0].set_xlim(-32,32); ax[r,0].set_ylim(-35,62)
    ax[r,1].plot(q[:len(raw)],d); ax[r,1].set_title(k+" outline shift")
    for j,(z,t,v) in enumerate(((T,"sealed skin h",None),(np.where(ok,T-H,np.nan),"skin change",.3))):
        m=ax[r,2+j].imshow(z.T,origin="lower",extent=[U[0],U[-1],V[0],V[-1]],vmin=None if v is None else -v,vmax=v,cmap="viridis" if v is None else "RdBu"); ax[r,2+j].plot(*O.T,"r",lw=.7); ax[r,2+j].set_ylim(-45,58); ax[r,2+j].set_title(t); p.colorbar(m,ax=ax[r,2+j])
p.tight_layout(); p.savefig("ear/shape.png",dpi=42); np.savez("ear/shape.npz",**out)
