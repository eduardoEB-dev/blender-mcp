# blur filled voxels, naive surface nets -> quad mesh. args: SIGMA_mm STEP(vox)
import numpy as np, sys
from scipy import ndimage as ndi
SIG=float(sys.argv[1]); ST=int(sys.argv[2])
g=np.load('occ_filled.npz'); occ=g['occ']; xs,ys,zs=g['xs'],g['ys'],g['zs']; S=0.5
o32=occ.astype(np.float32)
F=ndi.gaussian_filter(o32,SIG/S)-0.5
GSIG=float(sys.argv[3]) if len(sys.argv)>3 else 0
if GSIG>0:
    # groove under nose: centerline from original front depth (z 186-216)
    any_=occ.any(1); first=occ.argmax(1); Yf=ys[first]
    cz=np.arange(186,217,1.0); cx=[]; cy=[]
    for z in cz:
        k=int((z-zs[0])/S); xi=np.where((xs>=236)&(xs<=250))[0]
        row=Yf[xi,k]; base=ndi.minimum_filter1d(row,25); j=np.argmax(row-base); cx.append(xs[xi[j]]); cy.append(row[j])
    cx=ndi.uniform_filter1d(np.array(cx),5,mode='nearest'); cy=ndi.uniform_filter1d(np.array(cy),5,mode='nearest')
    P=np.c_[cx,cy,cz]
    X,Yg,Z=np.meshgrid(xs,ys,zs,indexing='ij')
    box=(X>225)&(X<262)&(Yg<-55)&(Z>180)&(Z<222)
    pts=np.c_[X[box],Yg[box],Z[box]]
    dmin=np.full(len(pts),1e9)
    for a,b in zip(P[:-1],P[1:]):
        ab=b-a; t=np.clip(((pts-a)@ab)/(ab@ab),0,1); dmin=np.minimum(dmin,np.linalg.norm(pts-(a+t[:,None]*ab),axis=1))
    w=np.zeros(occ.shape,np.float32); ww=np.clip((7-dmin)/4,0,1); w[box]=ww*ww*(3-2*ww)
    F2=ndi.gaussian_filter(o32,GSIG/S)-0.5
    F=(1-w)*F+w*F2
    print('groove pts',len(P),'x',cx.min().round(1),cx.max().round(1),'tube voxels',int((w>0).sum()))
F=F[::ST,::ST,::ST]; ox,oy,oz=xs[0],ys[0],zs[0]; h=S*ST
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
V=(ci+acc/cnt[:,None])*h+[ox,oy,oz]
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
