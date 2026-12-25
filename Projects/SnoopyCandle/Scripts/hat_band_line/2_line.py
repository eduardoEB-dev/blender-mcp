"""band line height of original (zo) and ours (zh) -> cr line; venv"""
import numpy as np
from scipy.ndimage import gaussian_filter1d as G1, median_filter as M
d=np.load("b6/h.npz"); TH,Z=d["TH"],d["Z"]; k=np.r_[np.where(TH>=235)[0],np.where(TH<=20.5)[0]]; T=np.where(TH[k]<100,TH[k]+360,TH[k]); L={}
for n in("orig","hat"):
    R=d[n][k]; zg=(282.5+ (np.interp(T,[235,250,270,290,310,330,350,380],[282.6,285.2,287.,287.6,287.3,286.,284.7,284.5])-282.5)) if n=="orig" else None
    z0=zg if n=="orig" else L["orig"]+.5; out=[]
    for j in range(len(T)):
        m=np.abs(Z-z0[j])<1.6; r=R[j][m]; z=Z[m]; g=-np.gradient(G1(r,1),z); g=np.clip(g-.8,0,None); out.append((g*z).sum()/g.sum() if g.sum()>0 else np.nan)
    v=np.array(out); v=np.interp(T,T[np.isfinite(v)],v[np.isfinite(v)]); L[n]=G1(M(v,21),6,mode="nearest")
df=L["hat"]-L["orig"]; dz=G1(np.r_[np.full(80,df[:4].mean()),df,np.full(80,df[-20:].mean())],40)[80:-80]; dz=df[:4].mean()+(dz-df[:4].mean())*1. ; w=np.clip((T-235)/25,0,1); dz=df[:4].mean()*(1-w)+dz*w
print("T",T[::60].tolist()); print("orig",L["orig"][::60].round(2)); print("ours",L["hat"][::60].round(2)); print("dz",dz[::60].round(2))
S=np.unique(np.r_[np.arange(-7.5,-1.2,.15),np.arange(-1.2,1.2,.05),np.arange(1.2,9.01,.15)].round(3)); np.savez("b6/line.npz",T=T,zo=L["orig"],zn=L["orig"]+dz,S=S)
