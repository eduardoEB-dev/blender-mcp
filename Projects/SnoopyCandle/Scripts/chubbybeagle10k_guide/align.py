import numpy as np, struct
from scipy.spatial import cKDTree
SD='G:/Blender/blender-mcp/Projects/SnoopyCandle/'
b=open(SD+'STL/ChubbyBeagle/ChubbyBeagle10k.stl','rb').read(); n=struct.unpack('<I',b[80:84])[0]
a=np.frombuffer(b[84:84+n*50],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
v=a['v'].reshape(-1,3).astype(float); U,inv=np.unique(v.round(6),axis=0,return_inverse=True); T=inv.reshape(-1,3)
O=np.load('orig_pts.npz')['v']
# init: bbox
s=(O[:,2].max()-O[:,2].min())/(U[:,2].max()-U[:,2].min()); t=O.min(0)-U.min(0)*s
Rm=np.eye(3)
O=O[::3]; kd=cKDTree(O)
def sample(U,T,k=3):
    w=np.random.default_rng(0).dirichlet([1,1,1],size=(len(T),k)); return (U[T][:,None]*w[...,None]).sum(2).reshape(-1,3)
S=sample(U,T)
best=None
for yaw in (0,90,180,270):
    c,sn=np.cos(np.radians(yaw)),np.sin(np.radians(yaw)); Ry=np.array([[c,-sn,0],[sn,c,0],[0,0,1]])
    X0=S@Ry.T; s0=s; t0=O.mean(0)-(X0*s0).mean(0); R_=np.eye(3)
    for it in range(25):
        X=(X0*s0)@R_.T+t0; d,j=kd.query(X); m=d<np.percentile(d,90); A=X0[m]; B=O[j[m]]
        ca,cb=A.mean(0),B.mean(0); H=(A-ca).T@(B-cb); u_,S_,vt=np.linalg.svd(H); Rn=vt.T@u_.T
        if np.linalg.det(Rn)<0: vt[-1]*=-1; Rn=vt.T@u_.T
        s0=S_.sum()/((A-ca)**2).sum(); R_=Rn; t0=cb-s0*R_@ca
    d,_=kd.query((X0*s0)@R_.T+t0); print('yaw',yaw,'median dist %.3f p90 %.3f scale %.2f'%(np.median(d),np.percentile(d,90),s0))
    if best is None or np.median(d)<best[0]: best=(np.median(d),R_@Ry,s0,t0)
_,Rb,sb,tb=best
OFF=np.array([700.382,-240.251,0.0])
UW=(U*sb)@Rb.T+tb+OFF
np.savez('chubbybeagle10k_aligned.npz',V=UW,T=T,R=Rb,s=sb,t=tb,off=OFF)
print('aligned bbox (V5 frame)',UW.min(0).round(1),UW.max(0).round(1))
