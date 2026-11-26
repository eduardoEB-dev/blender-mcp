from plib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
from common import section
import sys as _s
D=load_parts(); cen=np.load(SD+'pit_cen.npy')
states=[('source','s0.npz')]+([( 'preview',_s.argv[1])] if len(_s.argv)>1 else [])
nw=np.array([0,-0.913,0.407]); nw/=np.linalg.norm(nw); ex=np.array([1.,0,0]); up=np.cross(nw,ex); up=-up if up[2]<0 else up
eyes=[(1,'m','EyeL join'),(2,'c','EyeL dome'),(3,'r','EyeR join'),(4,'b','EyeR dome')]
EM={k:tri_mesh(D,k) for k,_,_ in eyes}
fig,axs=plt.subplots(len(states),3,figsize=(21,6.5*len(states)),squeeze=False)
for r,(lab,fn) in enumerate(states):
    S=np.load(SD+fn); V=S['V']; lv=S['lv']; T=np.array([(lv[s],lv[s+j],lv[s+j+1]) for s,t in zip(S['ls'],S['lt']) for j in range(1,t-1)])
    sel=np.linalg.norm(V[T].mean(1)-cen,axis=1)<12; T=T[sel]
    for c,(pn,xd,ttl) in enumerate([(up,ex,'across bridge (normal=up)'),(ex,up,'along bridge (normal=x)'),(np.cross(nw,up+ex*0)*0+ (up+ex)/np.sqrt(2),(ex-up)/np.sqrt(2),'diagonal')]):
        a_=axs[r][c]
        for k,col,n in eyes:
            Vk,Tk=EM[k]
            for p,q,_ in section(Vk,Tk,cen,None,pn):
                P=np.array([p,q])-cen
                if np.abs(P@xd).max()<6: a_.plot(P@xd,P@nw,col,lw=1)
        for p,q,_ in section(V,T,cen,None,pn):
            P=np.array([p,q])-cen
            if np.abs(P@xd).max()<6: a_.plot(P@xd,P@nw,'k',lw=1.2)
        a_.plot(0,0,'gx',ms=10); a_.set_aspect('equal'); a_.set_xlim(-5,5); a_.set_ylim(-4,3); a_.grid(alpha=.3); a_.set_title('%s: %s'%(lab,ttl))
plt.tight_layout(); plt.savefig(SD+'pit_sect.png',dpi=60)
