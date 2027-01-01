import numpy as np,json
D=np.load("rmap.npz");T=D["T"];Z=D["Z"];R=D["R"];O=D["O"];A=np.where(O,R,np.nan)
G=np.load("target.npz");co=G["co"];cx,cz,Rad,sg=G["cx"],G["cz"],G["Rad"],G["s"]
c=np.array([201.4,4.3]);d=np.array([9.3,36.6]);d/=np.linalg.norm(d);n=np.array([d[1],-d[0]])
def basis(phi,z):
    x=np.asarray(phi)/60.0;y=(np.asarray(z)-75)/10.0
    return np.stack([x**i*y**j for i in (0,2,4) for j in range(4)],-1)
Pc=lambda z:cx+sg*np.sqrt(Rad**2-(np.asarray(z)-cz)**2)
Tgt=lambda th,z:Pc(z)+basis(np.abs(th),z)@co-basis(0*np.asarray(th,float),z)@co
def Aint(th,z):
    i=th-T[0];j=(z-Z[0])/0.5;i0=int(np.floor(i));j0=int(np.floor(j));fi=i-i0;fj=j-j0
    q=A[i0:i0+2,j0:j0+2]
    return (q[0,0]*(1-fi)*(1-fj)+q[1,0]*fi*(1-fj)+q[0,1]*(1-fi)*fj+q[1,1]*fi*fj)
C=json.load(open("chain2.json"));P=np.array(C["pts"])
Rr=P[:,:2]-c;th=np.degrees(np.arctan2(Rr@n,Rr@d));r0=np.hypot(*Rr.T);z0=P[:,2]
th0=th.copy()
thr=th.copy()
for k in range(1,len(th)): th[k]=max(th[k],th[k-1]+0.25)
th=gsm0=th
print('backtracks fixed',np.abs(th-thr).max().round(2))
ZT=84.7;N=40
d0=r0-Tgt(th0,z0)
m0=np.array([((d0[k]-(Aint(th[k],z0[k]-1)-Tgt(th[k:k+1],z0[k:k+1]-1)[0])) if np.isfinite(Aint(th[k],z0[k]-1)) else np.nan) for k in range(len(th))])
m0=np.where(np.isfinite(m0),m0,np.nanmean(m0))
def gsm(v,sig):
    if sig<=0: return v
    W=np.exp(-0.5*((th[:,None]-th[None])/sig)**2);return (W@v)/W.sum(1)
m0s=gsm(m0,5)
Hc=ZT-z0
Dl=np.zeros((len(th),N+1))
for j in range(N+1):
    s=j/N;h00=2*s**3-3*s**2+1;h10=s**3-2*s**2+s
    raw=d0*h00+m0s*Hc*h10
    w=min(1,s/0.2);Dl[:,j]=(1-w)*raw+w*gsm(raw,6*min(1,s/0.2)+1e-9)
cols=[]
for k in range(len(th)):
    u=d*np.cos(np.radians(th[k]))+n*np.sin(np.radians(th[k]));col=[list(P[k])]
    for j in range(1,N+1):
        z=z0[k]+Hc[k]*j/N;rr=Tgt(th[k:k+1],np.array([z]))[0]+Dl[k,j]
        col.append([c[0]+u[0]*rr,c[1]+u[1]*rr,z])
    cols.append(col)
print("cols",len(cols),"th",th[0].round(1),th[-1].round(1),"max dth",np.diff(th).max().round(2),"m0 raw sd",m0.std().round(2),"bulge max",(Dl-np.outer(d0,1-0*Dl[0])).max().round(2))
json.dump({"idx":C["idx"],"cols":cols},open("patch.json","w"))
