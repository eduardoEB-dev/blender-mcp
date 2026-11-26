import numpy as np
D=np.load("nose0.npz"); V,F=D["V"],D["F"]
pl=np.load("plane.npy"); n=pl[:3]; d0=pl[3]
z=V@n-d0
# flat region outline centroid
flatF=np.all(np.abs(z[F])<0.005,axis=1)
A=0.5*np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
C=V[F].mean(1)
cen=(C[flatF]*A[flatF,None]).sum(0)/A[flatF].sum(); cen-= (cen@n-d0)*n
u=np.cross(n,[0,0,1.0]); u/=np.linalg.norm(u); w=np.cross(n,u)
P=V-cen; x=P@u; y=P@w; rho=np.hypot(x,y); phi=np.arctan2(y,x)
# vertex area
va=np.zeros(len(V)); np.add.at(va,F.ravel(),np.repeat(A/3,3))
def basis(phi,z,K=10,J=2):
    cols=[]
    for j in range(J+1):
        zz=z**j
        cols.append(zz)
        for k in range(1,K+1): cols+= [zz*np.cos(k*phi), zz*np.sin(k*phi)]
    return np.array(cols).T
def fit(mask,K,J,it=6):
    B=basis(phi[mask],z[mask],K,J); r=rho[mask]; wt=va[mask].copy()
    for _ in range(it):
        c=np.linalg.lstsq(B*np.sqrt(wt)[:,None],r*np.sqrt(wt),rcond=None)[0]
        res=r-B@c; s=1.4826*np.median(np.abs(res))+1e-6
        wt=va[mask]*np.minimum(1,1.5*s/np.maximum(np.abs(res),1e-9))
    return c
nf=z<-0.005
print("cen",cen.round(3))
for lo,hi in [(-8,-2.6),(-10,-3),(-7,-2.3)]:
  for K,J in [(8,2),(12,2),(12,3)]:
    m=nf&(z>lo)&(z<hi)
    c=fit(m,K,J)
    pred=basis(phi,z,K,J)@c; res=rho-pred
    out=[]
    for a,b in [(-12,-8),(-8,-5),(-5,-3),(-3,-2.3),(-2.3,-1.5),(-1.5,-1),(-1,-0.5),(-0.5,-0.005)]:
        mm=nf&(z>a)&(z<=b); out.append(f"[{a},{b}] rms{np.sqrt(np.mean(res[mm]**2)):.3f} mean{res[mm].mean():+.3f}")
    print(lo,hi,K,J," ".join(out))
