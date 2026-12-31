import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sl import seg,load
C=np.array([454.31,2.69]); H=load("Hat"); B=load("Cuff"); za=np.arange(258.6,300,.5); aa=np.radians(np.arange(10,250,.25))
def rm(M,mode):
    R=np.full((len(za),len(aa)),np.nan)
    for i,z in enumerate(za):
        A,Bb=seg(*M,z); 
        if not len(A): continue
        p=A-C; q=Bb-C; t0=np.arctan2(p[:,1],p[:,0])%(2*np.pi); dt=(np.arctan2(q[:,1],q[:,0])-t0+np.pi)%(2*np.pi)-np.pi; r0=np.hypot(*p.T); r1=np.hypot(*q.T); lo=np.minimum(t0,t0+dt); hi=np.maximum(t0,t0+dt)
        i0=np.searchsorted(aa,lo); i1=np.searchsorted(aa,hi)
        for j in np.where(i1>i0)[0]:
            for k in range(i0[j],i1[j]):
                f=(aa[k]-t0[j])/dt[j]; r=r0[j]+f*(r1[j]-r0[j])
                if mode=="out": R[i,k]=np.nanmax([R[i,k],r])
                elif r>45: R[i,k]=np.nanmin([R[i,k],r])
    return R
h=rm(H,"out"); b=rm(B,"in"); np.savez("rm.npz",h=h,b=b,za=za,aa=aa)
from scipy.ndimage import median_filter,gaussian_filter
f,a=plt.subplots(3,1,figsize=(26,24)); e=(10,250,za[0],za[-1])
for x,m,t,v in((a[0],h-np.nanmedian(h,0),"hat outer r minus column median",(-3,3)),(a[1],b-np.nanmedian(b,0),"band inner r minus median",(-3,3)),(a[2],b-h,"band-hat gap",(0,1.5))):
    im=x.imshow(m,origin="lower",extent=e,aspect="auto",vmin=v[0],vmax=v[1],cmap="turbo"); x.set_title(t); plt.colorbar(im,ax=x); x.set_xticks(range(10,250,10)); x.grid(alpha=.3)
plt.tight_layout(); plt.savefig("c3.png",dpi=50)
