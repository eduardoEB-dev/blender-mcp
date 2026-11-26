from plib import *
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
D=load_parts(); V=D['v0']; PL=polys(D,0); c0,ax,b1,b2,R=frame()
th,rho,h,_=polar(V,c0,ax,b1,b2,R)
near=np.linalg.norm(V-c0,axis=1)<34
# distances to eye parts (surface approx by dense verts)
def sdist(k):
    Vk,Tk=tri_mesh(D,k); P=np.vstack([Vk,(Vk[Tk[:,0]]+Vk[Tk[:,1]]+Vk[Tk[:,2]])/3]); return cKDTree(P)
ed={}
for k in (1,2,3,4):
    d,_=cKDTree(np.vstack([D['v%d'%k]])).query(V[near]); x=np.full(len(V),99.); x[near]=d; ed[k]=x
edR=np.minimum(ed[3],ed[4]); edL=np.minimum(ed[1],ed[2])
np.savez(SD+'eyedist.npz',edR=edR,edL=edL)
cand=[i for i,f in enumerate(PL) if near[f].all() and rho[f].max()<16 and rho[f].min()>-2 and np.abs(h[f]).max()<12]
N=np.array([pnormal(V,PL[i]) for i in cand])
E=edges_of(PL,cand); idx={f:k for k,f in enumerate(cand)}; mx=np.zeros(len(cand))
for e,fs in E.items():
    if len(fs)==2:
        a,b=idx[fs[0]],idx[fs[1]]; ang=np.degrees(np.arccos(np.clip(N[a]@N[b],-1,1))); mx[a]=max(mx[a],ang); mx[b]=max(mx[b],ang)
polys2=[]; keep=[]
for k,i in enumerate(cand):
    t=th[PL[i]].copy(); 
    if t.max()-t.min()>180: t[t<0]+=360
    t=np.where(t<-60+0,t+360,t) if False else t
    polys2.append(np.c_[t,rho[PL[i]]]); keep.append(k)
fig,axs=plt.subplots(3,1,figsize=(26,20))
def shift(p): 
    p=p.copy(); p[:,0]=np.where(p[:,0]<-90,p[:,0]+360,p[:,0]); return p
P2=[shift(p) for p in polys2]
for a_,val,cm,lim,tt in [(axs[0],N@ax,'RdBu',(-1,1),'n.ax'),(axs[1],np.minimum(mx,60),'magma_r',(0,60),'max dihedral'),(axs[2],h[[PL[i][0] for i in cand]],'viridis',(-10,4),'h along ax')]:
    pc=PolyCollection(P2,array=val,cmap=cm,edgecolors='none'); pc.set_clim(*lim); a_.add_collection(pc); plt.colorbar(pc,ax=a_)
    a_.set_xlim(-90,270); a_.set_ylim(-1.5,14); a_.set_title(tt); a_.grid(alpha=.3); a_.set_xticks(range(-90,271,15))
    cR=edR<0.15; cL=edL<0.15
    a_.plot(np.where(th[cR]<-90,th[cR]+360,th[cR]),rho[cR],'g.',ms=1); a_.plot(np.where(th[cL]<-90,th[cL]+360,th[cL]),rho[cL],'c.',ms=1)
plt.tight_layout(); plt.savefig(SD+'pmap.png',dpi=45)
