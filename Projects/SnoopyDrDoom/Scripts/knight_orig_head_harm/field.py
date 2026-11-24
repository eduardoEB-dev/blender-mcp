# distance fields + inside test on grid, head region H
import numpy as np, sys
from scipy.spatial import cKDTree
from scipy import ndimage
d=np.load('orig.npz'); V=d['V']; s=np.load('seam.npz'); F=s['F']; lab=s['lab']
h=float(sys.argv[1]) if len(sys.argv)>1 else 0.3
T=3.8
A=lab==1
lo=V[np.unique(F[A])].min(0)-8; hi=V[np.unique(F[A])].max(0)+8
nx,ny,nz=np.ceil((hi-lo)/h).astype(int)+1; print('grid',nx,ny,nz,nx*ny*nz/1e6,'M')
xs=lo[0]+h*np.arange(nx); ys=lo[1]+h*np.arange(ny); zs=lo[2]+h*np.arange(nz)
# inside via ray parity along each axis, majority vote
Tq=V[F]
sh=(nx,ny,nz); g=[xs,ys,zs]
def parity(ax):
    u,v=[i for i in range(3) if i!=ax]
    nu,nv,nw=sh[u],sh[v],sh[ax]
    i0=np.ceil((Tq[:,:,u].min(1)-lo[u])/h).astype(int); i1=np.floor((Tq[:,:,u].max(1)-lo[u])/h).astype(int)
    j0=np.ceil((Tq[:,:,v].min(1)-lo[v])/h).astype(int); j1=np.floor((Tq[:,:,v].max(1)-lo[v])/h).astype(int)
    keep=(i1>=i0)&(j1>=j0)&(i1>=0)&(j1>=0)&(i0<nu)&(j0<nv)
    cols=[];zz=[]
    eps=(1.7e-6,2.9e-6)
    for t in np.where(keep)[0]:
        a,b,c=Tq[t][:,[u,v,ax]]
        gi=np.arange(max(i0[t],0),min(i1[t],nu-1)+1); gj=np.arange(max(j0[t],0),min(j1[t],nv-1)+1)
        GI,GJ=np.meshgrid(gi,gj,indexing='ij'); px=lo[u]+h*GI.ravel()+eps[0]; py=lo[v]+h*GJ.ravel()+eps[1]
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-14: continue
        l1=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/den; l2=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/den; l3=1-l1-l2
        m=(l1>=0)&(l2>=0)&(l3>=0)
        if m.any(): cols.append((GI.ravel()*nv+GJ.ravel())[m]); zz.append((l1*a[2]+l2*b[2]+l3*c[2])[m])
    cols=np.concatenate(cols); zz=np.concatenate(zz); o=np.lexsort((zz,cols)); cols=cols[o]; zz=zz[o]
    out=np.zeros((nu,nv,nw),bool); st=np.r_[0,np.where(np.diff(cols))[0]+1,len(cols)]; odd=0
    for i in range(len(st)-1):
        z=zz[st[i]:st[i+1]]
        if len(z)%2: odd+=1; continue
        gi,gj=divmod(cols[st[i]],nv)
        for k in range(0,len(z),2):
            k0=int(np.ceil((z[k]-lo[ax])/h)); k1=int(np.floor((z[k+1]-lo[ax])/h))
            if k1>=k0: out[gi,gj,max(k0,0):min(k1,nw-1)+1]=True
    print('axis',ax,'odd',odd)
    return np.moveaxis(out,[0,1,2],[u,v,ax])
votes=parity(0).astype(np.int8)+parity(1)+parity(2)
inside=votes>=2
print('inside vox',inside.sum(),'disagree',((votes==1)|(votes==2)).sum())
# surface samples for distances
def samples(mask,step=0.15):
    P=[]
    t=Tq[mask]
    for _ in range(1):
        r=np.random.default_rng(0)
    area=0.5*np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    n=np.maximum(1,np.ceil(area/step**2)).astype(int)
    rep=np.repeat(np.arange(len(t)),n); r=np.random.default_rng(0)
    u=r.random(len(rep)); v=r.random(len(rep)); f=u+v>1; u[f]=1-u[f]; v[f]=1-v[f]
    tt=t[rep]; return tt[:,0]+u[:,None]*(tt[:,1]-tt[:,0])+v[:,None]*(tt[:,2]-tt[:,0])
Bm=~A
cen=Tq.mean(1); near=np.all((cen>lo-40)&(cen<hi+40),1)
SA=samples(A); SB=samples(Bm&near); print('samples',len(SA),len(SB))
G=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1).reshape(-1,3)
dA=cKDTree(SA).query(G,workers=-1)[0].reshape(nx,ny,nz)
dB=cKDTree(SB).query(G,workers=-1)[0].reshape(nx,ny,nz)
np.savez_compressed('field_%g.npz'%h,inside=inside,dA=dA.astype(np.float32),dB=dB.astype(np.float32),lo=lo,h=h,shape=(nx,ny,nz))
print('done')
