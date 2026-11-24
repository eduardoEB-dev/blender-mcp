# surface nets on precomputed field.npy (from nets2.py)
import numpy as np
F=np.load('field.npy'); ox,oy,oz,h,ST=np.load('field_meta.npy'); Ff=np.load('field_full.npy')
nx,ny,nz=F.shape
s=F>0
# cell has crossing
c=np.zeros((nx-1,ny-1,nz-1),np.uint8)
for dx in (0,1):
    for dy in (0,1):
        for dz in (0,1): c+=s[dx:nx-1+dx,dy:ny-1+dy,dz:nz-1+dz]
act=(c>0)&(c<8)
idx=-np.ones(act.shape,np.int64); ci=np.argwhere(act); idx[act]=np.arange(len(ci))
# vertex = mean of edge crossings
acc=np.zeros((len(ci),3)); cnt=np.zeros(len(ci))
corner=[(a,b,cc) for a in (0,1) for b in (0,1) for cc in (0,1)]
edges=[(p,q) for p in corner for q in corner if sum(abs(np.subtract(p,q)))==1 and p<q]
for p,q in edges:
    fp=F[ci[:,0]+p[0],ci[:,1]+p[1],ci[:,2]+p[2]]; fq=F[ci[:,0]+q[0],ci[:,1]+q[1],ci[:,2]+q[2]]
    m=(fp>0)!=(fq>0); t=fp[m]/(fp[m]-fq[m])
    pt=np.array(p)+t[:,None]*(np.subtract(q,p))
    acc[m]+=pt; cnt[m]+=1
G=ci+acc/cnt[:,None]   # grid-index coords
from scipy.ndimage import map_coordinates
from scipy.ndimage import spline_filter
G=G*ST                       # -> full-res index coords
Cf=spline_filter(Ff,order=3); gx,gy,gz=[spline_filter(a,order=3) for a in np.gradient(Ff)]
for it in range(4):
    c=G.T
    f=map_coordinates(Cf,c,order=3,prefilter=False); g=np.stack([map_coordinates(a,c,order=3,prefilter=False) for a in (gx,gy,gz)],1)
    step=-(f/np.maximum((g*g).sum(1),1e-6))[:,None]*g
    step=np.clip(step,-0.5,0.5); G=G+step
print('newton |f| after',np.abs(map_coordinates(Cf,G.T,order=3,prefilter=False)).mean())
V=G*(h/ST)+[ox,oy,oz]
# quads: for each grid edge with sign change, 4 surrounding cells
Q=[]
for ax in range(3):
    o1,o2=[a for a in range(3) if a!=ax]
    sl0=[slice(None)]*3; sl1=[slice(None)]*3; sl0[ax]=slice(0,-1); sl1[ax]=slice(1,None)
    ch=s[tuple(sl0)]!=s[tuple(sl1)]
    e=np.argwhere(ch)
    e=e[(e[:,o1]>0)&(e[:,o2]>0)&(e[:,o1]<[nx,ny,nz][o1]-1)&(e[:,o2]<[nx,ny,nz][o2]-1)]
    def cell(d1,d2):
        p=e.copy(); p[:,o1]-=d1; p[:,o2]-=d2; return idx[p[:,0],p[:,1],p[:,2]]
    a,b,cc,d=cell(1,1),cell(0,1),cell(0,0),cell(1,0)
    inside=s[e[:,0],e[:,1],e[:,2]]
    q=np.c_[a,b,cc,d]; q[inside]=q[inside][:,::-1]
    if ax==1: q=q[:,::-1]
    Q.append(q)
Q=np.vstack(Q); assert (Q>=0).all()
np.savez('nets.npz',v=V,q=Q)
print('verts',len(V),'quads',len(Q))
