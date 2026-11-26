import sys; sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=load(); V=D['v0']; T,_=tris(D['f0']); nn,ar=tmetrics(V,T)
F=np.load(SD+'frame.npz'); c0,ax,b1,b2,R=[F[k] for k in 'c0 ax b1 b2 R'.split()]
th,rho,h,r=topolar(V,c0,ax,b1,b2,R)
steep=np.zeros(len(V),bool); ext=np.zeros(len(V),bool)
s=np.abs(nn@ax)<0.5
np.logical_or.at(steep,T[s].ravel(),True); np.logical_or.at(ext,T[~s].ravel(),True)
fig,axs=plt.subplots(2,4,figsize=(28,12)); axs=axs.ravel()
for k,t in enumerate([-165,-150,-135,-120,-100,-80,-55,-35]):
    m=(np.abs(th-t)<1.5)&(rho>-1)&(rho<7)&(h>-5)
    A=axs[k]
    for mm,col,lab in [(m&ext&~steep,'b','ext only'),(m&steep&~ext,'r','steep only'),(m&steep&ext,'g','both')]:
        A.plot(rho[mm],h[mm],'.',color=col,ms=5,label=lab)
    A.set_title('theta %d'%t); A.grid(True,alpha=.4); A.legend(); A.set_xlim(-1,7)
plt.tight_layout(); plt.savefig(SD+'prof.png',dpi=45)
