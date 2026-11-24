# (body copy: zero-normal guard) Implicit Laplacian smooth of PlushDog head in place (same topology). Pinned verts (near mating parts) + below neck fixed.
# python head_smooth_solve.py dog.npz pin.npy out.npz T Z0 Z1 [RAMP mm: fade-in distance from pinned verts]
import sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
src,pinf,out=sys.argv[1:4]; T=float(sys.argv[4]); Z0=float(sys.argv[5]); Z1=float(sys.argv[6])
d=np.load(src); v=d['v']; t=d['t']; pin=np.load(pinf); n=len(v)
u=np.clip((v[:,2]-Z0)/(Z1-Z0),0,1); w=u*u*(3-2*u); w[pin]=0
RAMP=float(sys.argv[7]) if len(sys.argv)>7 else 0
if RAMP>0:
    from scipy.spatial import cKDTree
    dp,_=cKDTree(v[pin]).query(v); r=np.clip(dp/RAMP,0,1); w*=r*r*(3-2*r)
e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=np.unique(np.sort(e,1),axis=0)
A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
deg=np.asarray(A.sum(1)).ravel(); L=sp.eye(n)-sp.diags(1/deg)@A
S=(sp.eye(n)+sp.diags(T*w)@L).tocsc(); lu=sl.splu(S)
X=np.column_stack([lu.solve(v[:,k]) for k in range(3)])
def vol(x): a,b,c=x[t[:,0]],x[t[:,1]],x[t[:,2]]; return np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6
def vnorm(x):
    fn=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]); nn=np.zeros_like(x)
    for k in range(3): np.add.at(nn,t[:,k],fn)
    l=np.linalg.norm(nn,axis=1); return nn/np.maximum(l,1e-12)[:,None], l/6
V0=vol(v); V1=vol(X)
for _ in range(3):
    nn,ar=vnorm(X); dv=vol(v)-vol(X); h=dv/(ar*w).sum(); X=X+nn*(h*w)[:,None]
dev=np.linalg.norm(X-v,axis=1); m=w>0
print(f'T {T} moving {m.sum()} vol {V0:.0f} -> {V1:.0f} -> {vol(X):.0f}; dev p50 {np.median(dev[m]):.3f} p95 {np.percentile(dev[m],95):.3f} max {dev.max():.3f}; pinned max move {dev[~m].max():.2e}')
np.savez(out,v=X)
