import numpy as np
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
D=np.load("rmap.npz");T=D["T"];Z=D["Z"];R=D["R"];O=D["O"]
A=np.where(O,R,np.nan)
c=np.array([201.4,4.3]);d=np.array([9.3,36.6]);d/=np.linalg.norm(d);n=np.array([d[1],-d[0]])
P=[];Rv=[]
for i,t in enumerate(T):
    if abs(t)<110: continue
    phi=abs(180-abs(t))
    for j,z in enumerate(Z):
        if 63<=z<=86 and np.isfinite(A[i,j]): P.append((phi,z));Rv.append(A[i,j])
P=np.array(P);Rv=np.array(Rv)
def basis(phi,z):
    x=np.asarray(phi)/60.0;y=(np.asarray(z)-75)/10.0
    return np.stack([x**i*y**j for i in (0,2,4) for j in range(4)],-1)
w=np.ones(len(Rv),bool)
for it in range(10):
    co,*_=np.linalg.lstsq(basis(*P[w].T),Rv[w],rcond=None)
    res=Rv-basis(*P.T)@co; w=(res>-0.5)&(res<0.3)
print("kept",w.sum(),len(w),"rms",np.sqrt(np.mean(res[w]**2)))
# center profile from user's front picks mirrored: r in d-plane
F3=np.array([[196.72216796875,-14.01990795135498,66.62471771240234],[197.35894775390625,-12.405451774597168,75.38561248779297],[198.8349151611328,-8.799070358276367,84.73793029785156]])
rc=-((F3[:,:2]-c)@d); zc=F3[:,2]
# circle through (rc,zc) in r-z plane
A3=np.c_[2*rc,2*zc,np.ones(3)];b=rc**2+zc**2;cx,cz,k=np.linalg.solve(A3,b);Rad=np.sqrt(k+cx**2+cz**2)
def Pc(z):
    z=np.asarray(z); s=np.sign(rc[0]-cx); return cx+s*np.sqrt(Rad**2-(z-cz)**2)
print("center prof r",rc.round(2),"circle R",Rad.round(1),[round(float(Pc(z)),2) for z in (64,66.6,70,75.4,80,84.7)])
def Tgt(th,z): return Pc(z)+(basis(np.abs(th),z)@co-basis(0*np.asarray(th),z)@co)
np.savez("target.npz",co=co,cx=cx,cz=cz,Rad=Rad,s=np.sign(rc[0]-cx))
for z in (68,75,80,84.7): print(z,[round(float(Tgt(np.array([t]),np.array([z]))[0]),2) for t in (0,15,30,42,55)])
pp,zz=np.meshgrid(np.linspace(-60,60,121),np.linspace(62,85,47))
Fm=Tgt(pp.ravel(),zz.ravel()).reshape(pp.shape)
fig,ax=plt.subplots(1,2,figsize=(20,7))
im=ax[0].contourf(pp,zz,Fm,30,cmap='jet');plt.colorbar(im,ax=ax[0]);ax[0].set_title('back target r')
i0=np.searchsorted(T,-60);i1=np.searchsorted(T,61)
im=ax[1].imshow((A[i0:i1]-Tgt(T[i0:i1,None]+0*Z[None],Z[None]+0*T[i0:i1,None])).T,origin='lower',extent=[-60,60,56,96],aspect='auto',cmap='bwr',vmin=-3,vmax=3);plt.colorbar(im,ax=ax[1]);ax[1].set_title('existing - target')
plt.savefig("fit2.png",dpi=55)
