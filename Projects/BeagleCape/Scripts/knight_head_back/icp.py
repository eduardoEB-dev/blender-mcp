import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
d=np.load('clean_head.npz'); v,t=d['v'],d['t']
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); fa=np.linalg.norm(fn,axis=1)/2
c=v[t].mean(1)
cut=np.load('dist_prehood.npy')<0.3; ear=np.load('dist_ears.npy')<1.5
skin=(~cut)&(~ear)
# exclude neck (below head bottom) : neck faces z < 175
skin&= c[:,2]>176
rng=np.random.default_rng(0)
idx=rng.choice(np.where(skin)[0],6000,p=fa[skin]/fa[skin].sum())
P=c[idx]
s=np.load('beagle.npz'); sv,st=s['v'],s['t']
sc=sv[st].mean(1); sn=np.cross(sv[st[:,1]]-sv[st[:,0]],sv[st[:,2]]-sv[st[:,0]]); sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-30
tree=cKDTree(sc)
def umeyama(A,B):
    ma,mb=A.mean(0),B.mean(0); A0,B0=A-ma,B-mb
    U,S,Vt=np.linalg.svd(B0.T@A0/len(A)); D=np.eye(3); D[2,2]=np.sign(np.linalg.det(U@Vt))
    R=U@D@Vt; s=(S*np.diag(D)).sum()/A0.var(0).sum(); return s,R,mb-s*R@ma
# transform beaglecape->beagle frame: Q = s R P + T ; then later invert
def run(s,R,T,iters=60):
    for it in range(iters):
        Q=s*P@R.T+T
        dd,j=tree.query(Q)
        # point-to-plane projection target
        tgt=Q-((Q-sc[j])*sn[j]).sum(1)[:,None]*sn[j]
        keep=dd<np.quantile(dd,0.8)
        s2,R2,T2=umeyama(Q[keep],tgt[keep])
        s,R,T=s2*s,R2@R,s2*R2@T+T2
    Q=s*P@R.T+T; dd,_=tree.query(Q)
    return s,R,T,np.median(dd),np.quantile(dd,.8)
nose_d=np.array([235,-185,190.]); neck_d=np.array([200,-160,168.])
nose_s=np.array([0,-105,150.]); neck_s=np.array([0,0,100.])
best=None
for yaw in range(0,360,30):
  for pitch in (-30,0,30):
   for roll in (-20,0,20):
    R=Rot.from_euler('zxy',[yaw,pitch,roll],degrees=True).as_matrix()
    s0=np.linalg.norm(nose_s-neck_s)/np.linalg.norm(nose_d-neck_d)
    T=c[skin].mean(0); T=np.array([0,-30,150.])-s0*R@T
    r=run(s0,R,T,25)
    if best is None or r[4]<best[4]: best=r; print(yaw,pitch,roll,'scale',round(1/r[0],3),'med',round(r[3],2),'q80',round(r[4],2))
s,R,T,_,_=best
s,R,T,med,q8=run(s,R,T,100)
print('final 1/s',1/s,'med',med,'q80',q8)
np.savez('align.npz',s=s,R=R,T=T)
