# translation-only local fit of s20k to head around each eye (clean skin ring), then re-measure bands
import numpy as np, sys
sys.path.insert(0,'../under_eyeR_work'); from lib2 import *
from scipy.spatial import cKDTree
A=np.load('s20k_aligned.npz'); U,T=A['V'],A['T']
D,V,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
w=np.random.default_rng(0).dirichlet([1,1,1],size=(len(T),30)); S=(U[T][:,None]*w[...,None]).sum(2).reshape(-1,3)
for nm,mirr in (('EyeR',False),('EyeL',True)):
    X=V-2*((V@n-d))[:,None]*n if mirr else V
    th,rho,h,_=polar(X,c0,ax,b1,b2,R); near=np.linalg.norm(X-c0,axis=1)<24
    fitm=near&(rho>3.5)&(rho<12)&(np.abs(h)<9)
    P=V[fitm]; t=np.zeros(3)
    for it in range(30):
        dd,j=cKDTree(S+t).query(P); m=dd<np.percentile(dd,80); t+= (P[m]-(S[j[m]]+t)).mean(0)
    kd=cKDTree(S+t); print('%s shift %s |t| %.2f'%(nm,t.round(2),np.linalg.norm(t)))
    for lab,m in (('fit ring rho 3.5-12',fitm),('strip rho 0-3.5',near&(rho>0)&(rho<3.5)&(th>-170)&(th<-40)),('ref band rho 3.5-7.5',near&(rho>3.5)&(rho<7.5)&(th>-170)&(th<-40))):
        dd,_=kd.query(V[m]); print('   %-22s n %5d p50 %.2f p90 %.2f'%(lab,m.sum(),np.median(dd),np.percentile(dd,90)))
