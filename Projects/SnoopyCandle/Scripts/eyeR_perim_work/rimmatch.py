# Measure original EyeR rim height (source) vs sealed surface at the eye outline, per theta.
from sbuild import *
from scipy.ndimage import median_filter, gaussian_filter1d
D=load_parts(); c0,ax,b1,b2,R=frame()
V0,P0=load_state(SD+'s0.npz'); th0,rho0,h0,_=polar(V0,c0,ax,b1,b2,R)
V3,P3=load_state(SD+'f3.npz'); th3,rho3,h3,_=polar(V3,c0,ax,b1,b2,R)
near0=np.linalg.norm(V0-c0,axis=1)<30; near3=np.linalg.norm(V3-c0,axis=1)<30
nb=360; tc=np.arange(nb)-180+0.5
def binf(th): return (np.floor(th+180).astype(int))%nb
# source rim: ray down -ax at rho=RR just outside the outline, first (highest) hit on source head
def tris(V,P): return np.array([(f[0],f[j],f[j+1]) for f in P for j in range(1,len(f)-1)])
def rayh(V,P,rr):
    T=tris(V,P); C=V[T].mean(1); T=T[np.linalg.norm(C-c0,axis=1)<30]
    A=V[T[:,0]]; E1=V[T[:,1]]-A; E2=V[T[:,2]]-A
    out=np.full(nb,np.nan)
    for k in range(nb):
        t=np.radians(tc[k]); r=Rof(tc[k],R)+rr; o=c0+r*(np.cos(t)*b1+np.sin(t)*b2)+12*ax; d=-ax
        pv=np.cross(d,E2); det=(E1*pv).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0)
        tv=o-A; u=(tv*pv).sum(1)*inv; qv=np.cross(tv,E1); v=(qv@d)*inv; tt=(E2*qv).sum(1)*inv
        hit=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>0)
        if hit.any(): out[k]=12-tt[hit].min()
    return out
hr_s=gaussian_filter1d(median_filter(rayh(V0,P0,0.25),5,mode='wrap'),2,mode='wrap')
hs_ray=rayh(V3,P3,0.25)
# sealed: linear fit h(rho) of verts with |rho|<0.8 per 3-deg window -> value at rho=0
hs=np.full(nb,np.nan)
for k in range(nb):
    d=np.abs(((th3-tc[k])+180)%360-180); mm=near3&(d<1.5)&(np.abs(rho3)<0.8)&(h3>-12)
    if mm.sum()>=3:
        A=np.c_[np.ones(mm.sum()),rho3[mm]]; cf,*_=np.linalg.lstsq(A,h3[mm],rcond=None); hs[k]=cf[0]
ok=~np.isnan(hs); hs=np.interp(np.arange(nb),np.nonzero(ok)[0],hs[ok],period=nb); hs=gaussian_filter1d(hs,2,mode='wrap'); hs=hs_ray
dl=hr_s-hs
for t in range(-180,180,15):
    k=t+180; print('theta %4d  src rim h %6.2f  sealed h %6.2f  delta %6.2f'%(t,hr_s[k],hs[k],dl[k]))
np.savez(SD+'rimmatch.npz',tc=tc,hr=hr_s,hs=hs,dl=dl)
