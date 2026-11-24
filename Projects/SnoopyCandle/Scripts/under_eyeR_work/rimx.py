import sys; sys.path.insert(0,r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=load(); V=D['v0']; Fp=D['f0']; T,own=tris(Fp); nn,ar=tmetrics(V,T)
F=np.load(SD+'frame.npz'); c0,ax,b1,b2,R=[F[k] for k in 'c0 ax b1 b2 R'.split()]
th,rho,h,r=topolar(V,c0,ax,b1,b2,R)
# polygon normals (area weighted)
pn=np.zeros((len(Fp),3)); np.add.at(pn,own,nn*ar[:,None]); pa=np.linalg.norm(pn,axis=1); pn/=np.maximum(pa,1e-12)[:,None]
npv=(Fp>=0).sum(1)
Fi=np.where(Fp>=0,Fp,0)
pmaxrho=np.where(Fp>=0,rho[Fi],-9).max(1); pminrho=np.where(Fp>=0,rho[Fi],9).min(1)
pth=np.array([th[f[f>=0]].mean() for f in Fp]); ph=np.array([h[f[f>=0]].mean() for f in Fp])
near=(pminrho<1.0)&(pmaxrho>-2)&(np.abs(ph)<7)&(pth>-180)&(pth<0)&((np.abs((V[Fi[:,0]]-c0)@ax))<10)
wall=near&(np.abs(pn@ax)<0.5)
print('near',near.sum(),'wall',wall.sum(),'ngons near',(near&(npv>3)).sum())
# edges
from collections import defaultdict
E=defaultdict(list)
for i in np.nonzero(near)[0]:
    f=Fp[i][Fp[i]>=0]
    for k in range(len(f)): E[tuple(sorted((f[k],f[(k+1)%len(f)])))].append(i)
# rho histogram of wall polys
print('wall pmaxrho pct',np.percentile(pmaxrho[wall],[50,90,95,99,100]).round(2))
fig,axs=plt.subplots(3,1,figsize=(30,16))
wm=wall&(pmaxrho<0.6); sp=wall&(pmaxrho>=0.6)
for A,yv,lab in [(axs[0],rho,'rho'),(axs[1],h,'h')]:
    for ei,(e,fs) in enumerate(E.items()):
        w=[wm[f] for f in fs]
        if len(fs)==2 and w[0]!=w[1]:
            A.plot(th[list(e)],yv[list(e)],'r-',lw=1)
    A.grid(True,alpha=.4); A.set_xticks(range(-180,1,10)); A.set_title('wall(rho<0.6)/non-wall boundary edges: '+lab)
axs[2].plot(pth[sp],pmaxrho[sp],'k.',ms=3); axs[2].set_title('steep near-rim polys with maxrho>=0.6 (spikes)'); axs[2].grid(True); axs[2].set_xticks(range(-180,1,10))
plt.tight_layout(); plt.savefig(SD+'rimx.png',dpi=45)
