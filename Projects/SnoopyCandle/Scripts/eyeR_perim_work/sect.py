from plib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import section
D=load_parts(); c0,ax,b1,b2,R=frame()
nw=np.array([0,-0.913,0.407]); nw/=np.linalg.norm(nw); ex=np.array([1.,0,0]); up=np.cross(nw,ex); up=-up if up[2]<0 else up
objs=[(0,'k'),(3,'r'),(4,'b'),(1,'m'),(2,'c')]
TM={k:tri_mesh(D,k) for k,_ in objs}
o0=np.array([462.94,-60,244.])
fig,axs=plt.subplots(3,3,figsize=(18,12)); 
for a_,off in zip(axs.ravel(),np.linspace(-10,10,9)):
    o=o0+up*off
    for k,c in objs:
        V,T=TM[k]; sel=np.linalg.norm(V-o,axis=1).min()
        segs=section(V,T,o,None,up)
        for p,q,_ in segs:
            P=np.array([p,q])-o
            if np.abs(P@ex).max()<24: a_.plot(P@ex,P@nw,c,lw=0.7)
    a_.set_aspect('equal'); a_.set_xlim(-20,20); a_.set_ylim(-16,4); a_.grid(alpha=.3); a_.set_title('up off %.1f'%off); a_.axvline(0,ls=':')
plt.tight_layout(); plt.savefig(SD+'sect_bridge.png',dpi=70)
