"""target y(x,z) for the strip/wall crease = original shape + smooth offset to our hat (venv python, cwd = work folder)"""
import numpy as np
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, median_filter as M
from scipy.interpolate import RBFInterpolator as RBF
from matplotlib.path import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
d=np.load("c5/h.npz"); X,Z,H,O,Bm=(d[k] for k in("X","Z","hat","orig","brim")); ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); XX,ZZ=np.meshgrid(X,Z,indexing="ij")
a,b=np.searchsorted(X,[420.,423.6]); cr=X[a+np.argmax(np.nan_to_num(O[a:b],nan=-99),0)]; zt=278.; k=(Z>266.4)&(Z<297.5)
cr=M(cr,7); lo=Z<282.45; c2=cr.copy()
for g in(lo,~lo): c2[g]=G1(cr[g],4,mode="nearest")
cr=c2; bl=cr.copy(); g=(Z>271.8)&(Z<275.5); q_=np.polyfit(Z[g],cr[g],1); cr=np.where(Z<271.8,np.polyval(q_,Z),cr); print('strip/brim line',bl[k][:55:9].round(2),'crease',cr[k][:55:9].round(2))
S=np.full(H.shape,np.nan); W=S.copy(); cs=np.full((len(Z),2),np.nan); cw=cs.copy()
for j in np.where(k)[0]:
    for C,r in((cs,(cr[j]-.75,cr[j]-.2)),(cw,(cr[j]+.3,cr[j]+2.))):
        m=(X>=r[0])&(X<=r[1])&np.isfinite(O[:,j]); C[j]=np.polyfit(X[m]-cr[j],O[m,j],1)
# wall below the brim top: carry the rows above it down
g=(Z>274)&(Z<277.5); z0=274.
xw=X; Ow=O.copy(); base=np.stack([np.polyfit(Z[g]-z0,O[i,g],1) for i in range(len(X))]); low=ZZ<z0; Ow=np.where(low,base[:,1][:,None]+base[:,0][:,None]*(ZZ-z0),Ow)
for j in np.where(k)[0]:
    m=(X>=cr[j]+(.3 if Z[j]>=z0 else .7))&(X<=cr[j]+2.2); cw[j]=np.polyfit(X[m]-cr[j],Ow[m,j],1)
for C in(cs,cw):
    for g in(lo&k,~lo&k): C[g]=G1(C[g],3,axis=0,mode="nearest")
rz=np.zeros(H.shape); Os=G(np.where(np.isfinite(Ow),Ow,-60.),(2.5,1.6)); Ow=np.where((XX-cr[None]>1.0)&(XX<434.8),Os,Ow)   # soften the ledge step a little (no stairs)
for j in np.where(k)[0]:
    m=(X>=cr[j]+1.1)&(X<=cr[j]+2.4)
    if 281.8<Z[j]<285: cw[j]=np.polyfit(X[m]-cr[j],Ow[m,j],1)
cw[k]=G1(cw[k],1.2,axis=0,mode="nearest")
t=XX-cr[None]; jj=np.argmin(abs(Z-271.9)); S=np.where(t<-.3,O,cs[:,1]+cs[:,0]*t); W=np.where(t>1.2,Ow,cw[:,1]+cw[:,0]*t); s_=ss((t+.6)/.4); S=np.where((t<-.2)&(t>-.6),O*(1-s_)+(cs[:,1]+cs[:,0]*t)*s_,S)
# below the brim top: carry the strip's own cross-section (row z 271.9) down along the crease line
tj=t[:,jj]; sj=S[:,jj]
for j in np.where(k&(Z<271.9))[0]:
    lim=bl[j]-cr[j]-.3; row=np.interp(t[:,j],tj,sj); m=(t[:,j]>lim-.5)&(t[:,j]<lim); dy=np.mean((O[:,j]-row)[m]); b_=ss((t[:,j]-lim+.5)/.5); m2=(X>bl[j]-1.)&(X<bl[j]-.3); li=np.polyval(np.polyfit(X[m2],O[m2,j],1),X); v=ss((Z[j]-267.2)/3.); row=(row+dy)*v+li*(1-v); S[:,j]=np.where(b_>0,row*b_+np.nan_to_num(O[:,j])*(1-b_),O[:,j])
W=W+6*ss((271.05-ZZ)/1.4)   # no hat wall below the brim top, only the strip
lz=(ZZ<271.9)&k[None]; S=np.where(lz,G(np.where(np.isfinite(S),S,-60.),(0,2)),S)
T=np.minimum(S,W); T[:,~k]=O[:,~k]; W0=W.copy(); S0=S.copy()
# smooth offset ours-original
df=H-O; good=np.isfinite(df)&(np.abs(df)<1.6)&(((XX>418.9)&(XX<bl[None]-.5)&(ZZ>266.6)&(ZZ<290))|((t>.7)&(ZZ>274.2)&(ZZ<281.3))|((XX>427.3)&(ZZ>286.)&(ZZ<297))|((XX>424)&(ZZ>298)))
I=np.argwhere(good)[::17]; print("offset samples",len(I),np.percentile(df[good],[2,50,98]).round(2)); D=np.zeros(H.shape); q=np.argwhere(np.ones(H.shape,bool)); D=RBF(np.c_[X[I[:,0]],Z[I[:,1]]],df[I[:,0],I[:,1]],smoothing=3.,neighbors=300)(np.c_[X[q[:,0]],Z[q[:,1]]]).reshape(H.shape); D=np.clip(D,-.2,1.2)
T=T+D; S0=S0+D; W0=W0+D
P=np.array([(418.9,269.5),(419.7,267.),(421.8,266.8),(425,269.5),(425,272.6),(427,274.5),(434,274.7),(434,297),(418.9,297)])
w=ss((XX-418.9)/.8)*ss((434-XX)/5.5)*ss((297-ZZ)/7.5)*ss((ZZ-np.interp(XX,[418.9,419.7,421.8],[269.5,267.,266.8]))/1.5)*np.where(XX>425,ss((ZZ-np.interp(XX,[425,427,434],[272.6,274.5,274.7]))/1.),1)
Hc=np.where(np.isfinite(H)&~((ZZ<274.3)&(np.abs(H-T)>.8))&~((ZZ<273.4)&(XX>bl[None]-.35)),H,T)
Hx=np.full(H.shape,np.nan)      # low rows: our strip surface carried on straight past its old end, so the fade has no steps
jl=np.where((Z>266.3)&(Z<271.6))[0]; C=[]
for j in jl:
    m=(X>bl[j]-.75)&(X<bl[j]-.08)&np.isfinite(H[:,j])&(H[:,j]<-51.3); C.append(np.polyfit(X[m]-bl[j],H[m,j],1))
C=G1(np.array(C),3,axis=0,mode="nearest")
for j,c_ in zip(jl,C): Hx[:,j]=np.polyval(c_,X-bl[j])
Hx=G1(np.where(np.isfinite(Hx),Hx,0),0.01,axis=1); g=(ZZ<271.55)&(ZZ>266.35); b_=ss((XX-bl[None]+.65)/.5); Hc=np.where(g,np.where(b_>0,Hx*b_+np.where(np.isfinite(H),H,Hx)*(1-b_),H),Hc); Hc=np.where(np.isfinite(Hc),Hc,T); F=T*w+Hc*(1-w)
ins=Path(P).contains_points(np.c_[XX.ravel(),ZZ.ravel()]).reshape(H.shape); e=(F-H)[ins&np.isfinite(H)&(np.abs(H-F)<4)]; print("move p1/50/99",np.percentile(e,[1,50,99]).round(2),"max",np.abs(e).max().round(2))
np.savez("c5/f.npz",X=X,Z=Z,F=F,P=P)
# mesh columns follow the crease: column kc sits exactly on S=W
c=np.full(len(Z),np.nan)
for j in np.where(k)[0]:
    g=S0[:,j]-W0[:,j]; i=[i for i in range(len(X)-1) if g[i]<=0<g[i+1] and abs(X[i]-cr[j])<1.6 and Z[j]>271.1]
    if i: i=min(i,key=lambda i:abs(X[i]-cr[j])); c[j]=X[i]-g[i]*(X[i+1]-X[i])/(g[i+1]-g[i])
ok=np.isfinite(c); print("crease rows found",ok[k].sum(),"of",k.sum()); c=np.interp(Z,Z[ok],c[ok]); c=M(c,5); c=G1(c,1.5); kc=np.argmin(abs(X-422.)); of=c-X[kc]; print("crease x",c[k][::25].round(2))
XW=XX+of[None]*ss(1-np.abs(XX-X[kc])/3.); I2=lambda V:np.stack([np.interp(XW[:,j],X,V[:,j]) for j in range(len(Z))],1)
ex=lambda V:np.where(np.isfinite(V),V,0.); Tw=np.minimum(I2(ex(S0)),I2(ex(W0))); FW=Tw*I2(w)+I2(ex(Hc))*(1-I2(w))
np.savez("c5/f.npz",X=X,Z=Z,F=FW,P=P,XW=XW)
f,ax=p.subplots(3,6,figsize=(42,21))
for a,z in zip(ax.ravel(),(267,267.5,268,269,270,271,272,273,282,282.5,283,284,286,288,290,292,294,296)):
    j=np.argmin(abs(Z-z)); [a.plot(X,V[:,j],c,lw=l) for V,c,l in((O,"r",1),(Bm,"orange",2),(H,"g",2),(F,"b",2.5))]; a.set_title(str(z),fontsize=22); a.set_xlim(418,435); a.set_ylim(-58,-45); a.set_aspect("equal"); a.grid()
p.tight_layout(); p.savefig("c5/f.png",dpi=45)
