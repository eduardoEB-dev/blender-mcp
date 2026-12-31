# vertical gap by column between head/ear top and hat-assembly bottom, fine: ray heights through triangles
from sl import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H=.25; nx=int((X1-X0)/H); ny=int((Y1-Y0)/H)
def hmap(k,mode,lo,hi):
    v,t=load(k); p=v[t]; zmin=p[:,:,2].min(1); zmax=p[:,:,2].max(1); p=p[(zmax>lo)&(zmin<hi)]
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); p=p[(n[:,2]>0) if mode=="top" else (n[:,2]<0)]
    g=np.full((ny,nx),-np.inf if mode=="top" else np.inf); a=(p[:,:,0]-X0)/H-.5; b=(p[:,:,1]-Y0)/H-.5
    for q in range(len(p)):
        x0,x1=int(np.ceil(a[q].min())),int(np.floor(a[q].max())); y0,y1=int(np.ceil(b[q].min())),int(np.floor(b[q].max()))
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); (ax,bx,cx),(ay,by,cy)=a[q],b[q]; D=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(D)<1e-12: continue
        u=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/D; w=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/D; m=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
        Z=u*p[q,0,2]+w*p[q,1,2]+(1-u-w)*p[q,2,2]; s=g[y0:y1+1,x0:x1+1]; s[m]=np.maximum(s[m],Z[m]) if mode=="top" else np.minimum(s[m],Z[m])
    return g
top={k:hmap(k,"top",240,280) for k in("Head","EarL","EarR")}; bot={k:hmap(k,"bot",255,300) for k in("Hat","Brim","Cuff")}
np.savez("hm.npz",**top,**bot)
T=np.max(list(top.values()),0); B=np.min(list(bot.values()),0); g=np.where(np.isfinite(T)&np.isfinite(B),B-T,np.nan)
f,a=plt.subplots(1,3,figsize=(33,11)); e=(X0,X1,Y0,Y1)
im=a[0].imshow(np.where(np.isfinite(T)&(T>245),T,np.nan),origin="lower",extent=e,cmap="viridis",vmin=250,vmax=272); a[0].set_title("head+ear top z"); plt.colorbar(im,ax=a[0],shrink=.7)
im=a[1].imshow(np.where(np.isfinite(B)&(B<275),B,np.nan),origin="lower",extent=e,cmap="viridis",vmin=259,vmax=272); a[1].set_title("hat+brim+band bottom z"); plt.colorbar(im,ax=a[1],shrink=.7)
im=a[2].imshow(g,origin="lower",extent=e,cmap="RdYlBu",vmin=-1,vmax=3); a[2].set_title("vertical gap (red<0 blocks)"); plt.colorbar(im,ax=a[2],shrink=.7)
plt.tight_layout(); plt.savefig("a3.png",dpi=60)
# visible rim: per azimuth, outermost column of head where upper covers it
cx,cy=460,0; print("az: head rim r | head z there | band/brim/hat bottom z just there | gap | first upper part")
Uk=list(bot)
for az in range(0,360,10):
    r=np.arange(20,80,.25); x=cx+r*np.cos(np.radians(az)); y=cy+r*np.sin(np.radians(az)); ix=((x-X0)/H).astype(int); iy=((y-Y0)/H).astype(int); ok=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny); r,ix,iy=r[ok],ix[ok],iy[ok]
    t=T[iy,ix]; b=np.array([bot[k][iy,ix] for k in Uk]); m=np.isfinite(t)&(t>257)&np.isfinite(b.min(0))
    if not m.any(): print(az,"none"); continue
    j=np.where(m)[0]; j=j[-1:]; s=j[0]; ss=slice(max(0,s-40),s+1); gg=(b.min(0)-t)[ss]; gg=gg[np.isfinite(gg)]
    print(az,"r",r[s],"head z",t[s].round(2),"upper z",b[:,s].min().round(2),Uk[b[:,s].argmin()],"gap at rim",(b[:,s].min()-t[s]).round(2),"| last 10mm in: min",gg.min().round(2),"med",np.median(gg).round(2),"max",gg.max().round(2))
