import numpy as np, sys
sys.path.insert(0,'../under_eyeR_work'); from lib2 import *
from scipy.spatial import cKDTree
A=np.load('chubbybeagle10k_aligned.npz'); U,T=A['V'],A['T']
D,V,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
cL=c0-2*((c0@n-d))*n
def samp(U,T,k=30):
    w=np.random.default_rng(0).dirichlet([1,1,1],size=(len(T),k)); return (U[T][:,None]*w[...,None]).sum(2).reshape(-1,3)
# face region of head: within 30 mm of either eye centre, front-facing
face=(np.minimum(np.linalg.norm(V-c0,axis=1),np.linalg.norm(V-cL,axis=1))<30)&(V[:,1]<-30)
Hf=V[face]
near10=np.linalg.norm(U-(c0+cL)/2,axis=1)<60
Tn=T[near10[T].all(1)]; S=samp(U,Tn)
print('10k tris in face area',len(Tn),'edge len p50 %.2f mm'%np.median(np.linalg.norm(U[Tn[:,1]]-U[Tn[:,0]],axis=1)))
# rigid local ICP 10k->head (head fixed)
kdH=cKDTree(Hf); Rl=np.eye(3); tl=np.zeros(3)
for it in range(30):
    X=S@Rl.T+tl; dd,j=kdH.query(X); m=dd<np.percentile(dd,80)
    a,b=X[m],Hf[j[m]]; ca,cb=a.mean(0),b.mean(0); H=(a-ca).T@(b-cb); u_,_,vt=np.linalg.svd(H); Rn=vt.T@u_.T
    if np.linalg.det(Rn)<0: vt[-1]*=-1; Rn=vt.T@u_.T
    Rl=Rn@Rl; tl=Rn@tl+cb-Rn@ca
print('local fit rotation deg %.2f shift %s'%(np.degrees(np.arccos(np.clip((np.trace(Rl)-1)/2,-1,1))),np.round(tl,2)))
U2=U@Rl.T+tl; S2=S@Rl.T+tl; kdS=cKDTree(S2)
np.savez('chubbybeagle10k_facefit.npz',V=U2,T=T)
for nm,cc in (('EyeR',c0),('EyeL',cL)):
    th,rho,h,_=polar(V if nm=='EyeR' else V-2*((V@n-d)[:,None])*n,c0,ax,b1,b2,R)
    for lo,hi in ((0.3,1.5),(1.5,3.5),(3.5,6.5),(6.5,12)):
        m=face&(rho>=lo)&(rho<hi)&(th>-170)&(th<-40)&(np.abs(h)<10)
        dd,_=kdS.query(V[m]); print('%s rho %4.1f-%4.1f (lower arc) n %4d  dist to 10k: p50 %.2f p90 %.2f max %.2f'%(nm,lo,hi,m.sum(),np.median(dd),np.percentile(dd,90),dd.max()))
