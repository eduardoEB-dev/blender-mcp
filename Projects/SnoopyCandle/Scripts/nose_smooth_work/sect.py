import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D=np.load("nose0.npz"); V,F=D["V"],D["F"]
pl=np.load("plane.npy"); n=pl[:3]; d0=pl[3]
cen=np.array([462.955,-73.308,221.626])
u=np.cross(n,[0,0,1.0]); u/=np.linalg.norm(u); w=np.cross(n,u)
def frame(X): P=X-cen; return P@u,P@w,P@n-(cen@n-d0)*0  # z rel plane
x,y,z=frame(V); z=V@n-d0
fig,axs=plt.subplots(3,4,figsize=(20,14)); axs=axs.ravel()
for i,ang in enumerate(range(0,360,30)):
    a=np.radians(ang); dirv=np.array([np.cos(a),np.sin(a)]); nrm=np.array([-np.sin(a),np.cos(a)])
    # intersect triangle edges with half-plane through axis
    pts=[]
    for e in [(0,1),(1,2),(2,0)]:
        A=np.c_[x[F[:,e[0]]],y[F[:,e[0]]]]; B=np.c_[x[F[:,e[1]]],y[F[:,e[1]]]]
        sa=A@nrm; sb=B@nrm; m=(sa*sb<0)
        t=sa[m]/(sa[m]-sb[m]); Pq=A[m]+(B[m]-A[m])*t[:,None]; zq=z[F[m,e[0]]]+(z[F[m,e[1]]]-z[F[m,e[0]]])*t
        r=Pq@dirv; k=r>0; pts.append(np.c_[r[k],zq[k]])
    p=np.vstack(pts); ax=axs[i]; ax.plot(p[:,0],p[:,1],'.',ms=2); ax.set_title(f"phi {ang}"); ax.set_aspect('equal'); ax.grid(True)
    ax.set_ylim(-8,0.5)
plt.tight_layout(); plt.savefig("sect.png",dpi=70)
