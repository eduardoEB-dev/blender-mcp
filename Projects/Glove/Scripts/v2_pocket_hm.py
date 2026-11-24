import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S="C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6a01ea2b-0d28-4725-b87c-ff69bb2d39d8/scratchpad/"
d=np.load(S+'mf.npz'); v=d['v'].copy(); t=d['t']; p=d['p']; v+=np.array([0.0021762847900390625,0.00159454345703125,50.802504511550069])
# front = -Y; rasterize min y
h=.1; xs=np.arange(-30,36,h); zs=np.arange(8,66,h)
Y=np.full((len(zs),len(xs)),np.nan); P=np.zeros(Y.shape,int)
for i,(a,b,c) in enumerate(t):
    A,B,C=v[a],v[b],v[c]
    x0,x1=min(A[0],B[0],C[0]),max(A[0],B[0],C[0]); z0,z1=min(A[2],B[2],C[2]),max(A[2],B[2],C[2])
    if x1<xs[0] or x0>xs[-1] or z1<zs[0] or z0>zs[-1]: continue
    i0=max(int((x0-xs[0])/h),0);i1=min(int((x1-xs[0])/h)+2,len(xs));j0=max(int((z0-zs[0])/h),0);j1=min(int((z1-zs[0])/h)+2,len(zs))
    X,Z=np.meshgrid(xs[i0:i1],zs[j0:j1])
    D=(B[0]-A[0])*(C[2]-A[2])-(C[0]-A[0])*(B[2]-A[2])
    if abs(D)<1e-9: continue
    u=((X-A[0])*(C[2]-A[2])-(C[0]-A[0])*(Z-A[2]))/D; w=((B[0]-A[0])*(Z-A[2])-(X-A[0])*(B[2]-A[2]))/D
    m=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
    if not m.any(): continue
    y=A[1]+u*(B[1]-A[1])+w*(C[1]-A[1])
    sub=Y[j0:j1,i0:i1]; ps=P[j0:j1,i0:i1]
    k=m&~(sub<y)   # keep min y
    sub[k]=y[k]; ps[k]=p[i]
np.savez(S+'hm.npz',Y=Y,P=P,xs=xs,zs=zs)
print(np.nanmin(Y),np.nanmax(Y))
fig,ax=plt.subplots(1,2,figsize=(16,8))
e=[xs[0],xs[-1],zs[0],zs[-1]]
g=np.gradient(np.nan_to_num(Y,nan=0),h); sh=g[0]*.6+g[1]*.6
ax[0].imshow(Y,origin='lower',extent=e,cmap='turbo',vmin=-9,vmax=-1); ax[0].contour(xs,zs,Y,levels=np.arange(-12,0,.5),colors='k',linewidths=.3)
ax[1].imshow(np.clip(sh,-1.5,1.5),origin='lower',extent=e,cmap='gray'); ax[1].imshow(np.ma.masked_where(P==0,P),origin='lower',extent=e,cmap='autumn',alpha=.45)
for a in ax: a.set_xticks(range(-30,36,5)); a.set_yticks(range(10,66,5)); a.grid(alpha=.4)
plt.tight_layout(); plt.savefig(S+'hm.png',dpi=80)
