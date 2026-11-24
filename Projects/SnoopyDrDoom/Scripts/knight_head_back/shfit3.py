import numpy as np
from scipy.special import sph_harm_y
exec(open('vox.py').read())
c0=np.array([0.,20.,152.]); L=10
S=np.load('snoopy.npz'); C=np.load('candle_head.npz')
P1,_=surf_samples(S['v'],S['t'],0.6); P2,_=surf_samples(C['v'],C['t'],0.6)
P1=P1[(P1[:,2]>=187)&(np.abs(P1[:,0])<40)]
P2=P2[(P2[:,2]<187)]
P=np.r_[P1,P2]
keep=(P[:,1]>-25)&(P[:,2]>104)&~((np.abs(P[:,0])>33)&(P[:,2]<190))
# drop dowel hole + flat top of candle (z>185 handled by P1)
keep&=~((P[:,2]>170)&(P[:,2]<187)&(np.hypot(P[:,0],P[:,1]-17)<17))
P=P[keep]
d=P-c0; r=np.linalg.norm(d,axis=1); th=np.arccos(np.clip(d[:,2]/r,-1,1)); ph=np.arctan2(d[:,1],d[:,0])
def basis(th,ph):
    B=[]
    for l in range(L+1):
        for m in range(-l,l+1):
            Y=sph_harm_y(l,abs(m),th,ph)
            B.append(np.sqrt(2)*(-1)**m*(Y.imag if m<0 else Y.real) if m!=0 else Y.real)
    return np.array(B).T
B=basis(th,ph)
# keep only one sample per cell? multiple hits on a ray (non-star) -> check
ll=np.concatenate([[l]*(2*l+1) for l in range(L+1)]).astype(float)
for lam in (1e-6,):
    reg=lam*len(P)*np.diag((ll*(ll+1))**2)
    a=np.linalg.solve(B.T@B+reg,B.T@r)
    res=B@a-r
    seam=np.load('seam_pts.npy'); ds=seam-c0; rs=np.linalg.norm(ds,axis=1)
    bs=basis(np.arccos(ds[:,2]/rs),np.arctan2(ds[:,1],ds[:,0]))
    print('lam',lam,'rms',np.sqrt((res**2).mean()).round(3),'seam delta pct',np.percentile(bs@a-rs,[0,5,50,95,100]).round(1))
res=B@a-r; print('samples',len(P),'rms',np.sqrt((res**2).mean()).round(3),'p99',np.percentile(np.abs(res),99).round(2))
# lookup table
T=np.linspace(0,np.pi,361); Ph=np.linspace(-np.pi,np.pi,721)
TT,PP=np.meshgrid(T,Ph,indexing='ij'); tab=(basis(TT.ravel(),PP.ravel())@a).reshape(TT.shape)
np.savez('shfit.npz',c0=c0,tab=tab,T=T,Ph=Ph)
# star-shape check: rays from c0 hitting snoopy samples with multiple radii
