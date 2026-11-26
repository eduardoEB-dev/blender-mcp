from plib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import sys as _s
fn=_s.argv[1] if len(_s.argv)>1 else 's0.npz'
D=load_parts(); cen=np.load(SD+'pit_cen.npy'); S=np.load(SD+fn); V=S['V']; lv=S['lv']
PL=[lv[s:s+t] for s,t in zip(S['ls'],S['lt'])]
near=np.linalg.norm(V-cen,axis=1)<7; F=[i for i,f in enumerate(PL) if near[f].all()]
N=np.array([pnormal(V,PL[i]) for i in F]); A=np.array([np.linalg.norm(np.cross(V[PL[i][1]]-V[PL[i][0]],V[PL[i][2]]-V[PL[i][0]]))/2 for i in F])
nw=np.array([0,-0.913,0.407]); nw/=np.linalg.norm(nw)
# local crest frame: average normal of front faces within 3mm (area weighted)
C=np.array([V[PL[i]].mean(0) for i in F]); m=(np.linalg.norm(C-cen,axis=1)<3.5)&(N@nw>0.6)
n0=(N[m]*A[m,None]).sum(0); n0/=np.linalg.norm(n0)
up=np.array([0,0.407,0.913]); s_=up-n0*(up@n0); s_/=np.linalg.norm(s_); x_=np.cross(s_,n0)
if x_[0]<0: x_=-x_
Y=V-cen; X2=np.c_[Y@x_,Y@s_]; H=Y@n0
# quadratic crest fit on front faces' verts in annulus 1.6..4.5 (exclude lips: |x|... use robust)
vm=np.zeros(len(V),bool)
for i in np.nonzero((N@n0>0.9)&(A>0.02))[0]: vm[PL[F[i]]]=True
r=np.hypot(*X2.T); fitm=vm&(X2[:,0]>0.4)&(X2[:,0]<2.7)&(np.abs(X2[:,1])<5)&(H>-1.5)
def design(P): x,s=P.T; return np.c_[np.ones(len(x)),x,s,x*x,x*s,s*s]
bw=np.array([[a,b,1-a-b] for a in np.linspace(0.05,0.9,6) for b in np.linspace(0.05,0.9,6) if a+b<0.95])
SP=[]
for i in np.nonzero((N@n0>0.9))[0]:
    f=PL[F[i]]
    if len(f)!=3: continue
    SP.append(bw@V[f])
SP=np.vstack(SP)-cen; SX=np.c_[SP@x_,SP@s_]; SH=SP@n0
sm=(SX[:,0]>0.4)&(SX[:,0]<2.7)&(np.abs(SX[:,1])<5)&(SH>-1.5)
for it in range(4):
    cf,*_=np.linalg.lstsq(design(SX[sm]),SH[sm],rcond=None); rs=SH-design(SX)@cf
    sd=np.std(rs[sm]); sm&=np.abs(rs)<2.5*sd+0.02
res=H-design(X2)@cf; fitm=sm
print('n0',np.round(n0,3),'x_',np.round(x_,3),'s_',np.round(s_,3),'fit sd %.3f n %d'%(np.std(rs[sm]),sm.sum()))
if fn=='s0.npz': np.savez(SD+'pitframe.npz',cen=cen,n0=n0,x_=x_,s_=s_,cf=cf)
fig,ax=plt.subplots(1,2,figsize=(22,10))
P=[X2[PL[F[i]]] for i in range(len(F))]
fr=np.array([res[PL[F[i]]].mean() for i in range(len(F))])
for a_,val,cm,lim,t in [(ax[0],fr,'RdBu_r',(-0.3,0.3),'height residual vs quad crest fit (mm)'),(ax[1],N@n0,'RdBu',(-1,1),'n.n0')]:
    pc=PolyCollection(P,array=val,cmap=cm,edgecolors='k',linewidths=0.15); pc.set_clim(*lim); a_.add_collection(pc); plt.colorbar(pc,ax=a_)
    a_.set_xlim(-4,5); a_.set_ylim(-5,5); a_.set_aspect('equal'); a_.set_title(t+' '+fn); a_.plot(0,0,'gx',ms=12)
plt.tight_layout(); plt.savefig(SD+'pitmap_%s.png'%fn.split('.')[0],dpi=55)
