import sys; sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=load(); V=D['v0']; T,_=tris(D['f0'])
EV=D['v3']; c0,ax,b1,b2=eyeframe(EV); print('eyeR c',c0.round(2),'ax',ax.round(3),'b1',b1.round(3),'b2',b2.round(3))
TB,_=tris(D['f3']); TD,_=tris(D['f4'])
# eye projected radius by angle
ang=np.degrees(np.arctan2((EV-c0)@b2,(EV-c0)@b1)); rr=np.hypot((EV-c0)@b2,(EV-c0)@b1)
th=list(range(-170,-5,15))
fig,axs=plt.subplots(3,4,figsize=(26,17)); axs=axs.ravel()
for k,t in enumerate(th):
    d=np.cos(np.radians(t))*b1+np.sin(np.radians(t))*b2; pn=np.cross(ax,d)
    for VV,TT,col,lw in [(V,T,'k',1),(D['v3'],TB,'m',.6),(D['v4'],TD,'c',.6)]:
        for p,q,_ in section(VV,TT,c0,d,pn):
            if (p-c0)@d<0 and (q-c0)@d<0: continue
            axs[k].plot([(p-c0)@d,(q-c0)@d],[(p-c0)@ax,(q-c0)@ax],col,lw=lw)
    m=np.abs(((ang-t+180)%360)-180)<3
    rmax=rr[m].max(); axs[k].set_xlim(rmax-4,rmax+6); axs[k].set_ylim(-6,4); axs[k].set_aspect('equal'); axs[k].grid(True,alpha=.4); axs[k].set_title('theta %d (rim r %.1f)'%(t,rmax))
plt.tight_layout(); plt.savefig(SD+'sect.png',dpi=50)
