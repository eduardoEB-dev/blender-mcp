import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
from scipy.spatial import cKDTree
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
t=np.load(S+r"\topR.npz"); us,vs=t['us'],t['vs']; H=np.load(S+r"\topH.npz")['H']; st=0.05
hit=np.isfinite(H)
m=hit
from matplotlib.path import Path as _P
_b=np.load(S+r"\domebuild_R2.npz"); _dr=np.load(S+"/topH.npz")['dr']
_G=np.stack(np.meshgrid(us,vs),-1).reshape(-1,2); _in=_P(_b['ring']).contains_points(_G).reshape(H.shape)
band=_in&(_dr<0.35); print('ring band cells added mm2 %.3f'%((band&~m).sum()*st*st)); m=m|band
m=nd.binary_closing(np.pad(m,3),iterations=2)[3:-3,3:-3]&_in
m=(nd.distance_transform_edt(~m)*st<=0.12+1e-6)|~_in
print('grown 0.12')
lab,nl=nd.label(m,structure=np.ones((3,3))); sz=nd.sum(m,lab,range(1,nl+1)); m=lab==1+np.argmax(sz)
holes=nd.binary_fill_holes(m)&~m; hl,nh=nd.label(holes); hs=nd.sum(holes,hl,range(1,nh+1))*st*st
m|=np.isin(hl,1+np.where(hs<0.3)[0])   # fill pits/pinholes <0.3 mm2 in footprint
print('components',nl,'kept area mm2 %.2f'%(m.sum()*st*st),'filled small holes',int((hs<0.3).sum()),'big holes',int((hs>=0.3).sum()))
# fill H everywhere by nearest valid inside m (for interpolation at edges)
Hv=np.where(m&np.isfinite(H),H,np.nan); idx=nd.distance_transform_edt(np.isnan(Hv),return_distances=False,return_indices=True)
Hf=Hv[tuple(idx)]
# smooth only tiny noise in top (raycast) with 1-cell median
Hf=nd.gaussian_filter(Hf,1.5)
pad=4; ms=nd.gaussian_filter(np.pad(m,pad).astype(float),0.8)
us2=us[0]+st*(np.arange(len(us)+2*pad)-pad); vs2=vs[0]+st*(np.arange(len(vs)+2*pad)-pad)
cs=plt.contour(us2,vs2,ms,levels=[0.5]); loops=[p[:-1] for p in cs.allsegs[0] if len(p)>10]
# resample loops evenly at 0.06
R=[]
for p in loops:
    q=np.vstack([p,p[:1]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    k=max(8,int(L[-1]/0.06)); s=np.linspace(0,L[-1],k,endpoint=False)
    R.append(np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])])
# smooth loops along length (window ~0.3 mm) then snap near-oval pts onto oval
_ring=np.load(S+"/domebuild_R2.npz")['ring']; _rd=np.vstack([_ring,_ring[:1]])
def _proj(q):
    A=_rd[:-1]; B=_rd[1:]; AB=B-A; out=q.copy(); dmin=np.full(len(q),9e9)
    for c in range(0,len(A),200):
        a=A[c:c+200]; ab=AB[c:c+200]
        t=np.clip(((q[:,None,:]-a[None])*ab[None]).sum(-1)/(ab*ab).sum(-1)[None],0,1)
        P=a[None]+t[...,None]*ab[None]; d=np.hypot(*(q[:,None,:]-P).transpose(2,0,1))
        k=d.argmin(1); dd=d[np.arange(len(q)),k]; better=dd<dmin
        out[better]=P[np.arange(len(q)),k][better]; dmin[better]=dd[better]
    return out,dmin
R2=[]
for r in R:
    w=5; k=np.ones(w)/w
    sm=np.c_[np.convolve(np.r_[r[-w:,0],r[:,0],r[:w,0]],k,'same')[w:-w],np.convolve(np.r_[r[-w:,1],r[:,1],r[:w,1]],k,'same')[w:-w]]
    pr,dm=_proj(sm); snap=dm<0.1; sm[snap]=pr[snap]; R2.append(sm)
R=R2
print('loops',len(R),[len(r) for r in R])
allb=np.vstack(R); tb=cKDTree(allb)
G=np.stack(np.meshgrid(us[::2],vs[::2]),-1).reshape(-1,2); mi=m[::2,::2].reshape(-1)
G=G[mi]; G=G[tb.query(G)[0]>0.07]
pts=np.vstack([allb,G])
Hi=RegularGridInterpolator((vs,us),Hf,bounds_error=False,fill_value=None)
Hp=Hi(pts[:,::-1])
b=np.load(S+r"\domebuild_R2.npz"); ring=b['ring']; f=LinearNDInterpolator(np.vstack([ring,b['inner']]),np.r_[b['hr'],b['hi']])
Dp=f(pts); nanm=np.isnan(Dp)
if nanm.any(): Dp[nanm]=b['hr'][cKDTree(ring).query(pts[nanm])[1]]
Mi=RegularGridInterpolator((vs2,us2),ms,bounds_error=False,fill_value=0)
np.savez(S+r"\cutbuild.npz",pts=pts,nb=np.array([len(r) for r in R]),Hp=Hp,Dp=Dp,ms=ms,us2=us2,vs2=vs2)
print('pts',len(pts),'H range %.2f-%.2f'%(Hp.min(),Hp.max()))
