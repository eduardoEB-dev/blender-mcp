import numpy as np, sys
sys.path.insert(0,'../under_eyeR_work'); from lib2 import *
from scipy.spatial import cKDTree
A=np.load('s20k_aligned.npz'); U,T=A['V'],A['T']
O=np.load('orig_pts.npz')['v']+np.array([700.382,-240.251,0])
D,V,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
cL=c0-2*((c0@n-d))*n
w=np.random.default_rng(0).dirichlet([1,1,1],size=(len(T),30)); S=(U[T][:,None]*w[...,None]).sum(2).reshape(-1,3); kdS=cKDTree(S)
kdO=cKDTree(O)
for nm,cc in (('EyeR',c0),('EyeL',cL)):
    m=(np.linalg.norm(V-cc,axis=1)<25)&(np.linalg.norm(V-cc,axis=1)>13)&(V[:,1]<-35)
    d1,_=kdS.query(V[m]); d2,_=kdO.query(V[m])
    print('%s skin ring 13-25 mm from eye centre n %d | head->s20k p50 %.2f p90 %.2f | head->original p50 %.2f p90 %.2f'%(nm,m.sum(),np.median(d1),np.percentile(d1,90),np.median(d2),np.percentile(d2,90)))
# s20k vs original near face
mm=np.linalg.norm(S-(c0+cL)/2,axis=1)<45; d3,_=kdO.query(S[mm]); print('s20k->original face area p50 %.2f p90 %.2f'%(np.median(d3),np.percentile(d3,90)))
# near-eye bands (strip + reference ring) in EyeR polar frame, both eyes via mirror
for nm,X in (('EyeR',V),('EyeL',V-2*((V@n-d))[:,None]*n)):
    th,rho,h,_=polar(X,c0,ax,b1,b2,R); near=np.linalg.norm(X-c0,axis=1)<22
    for lo,hi in ((0,3.5),(3.5,7.5)):
        m=near&(rho>lo)&(rho<hi)&(th>-170)&(th<-40)
        d1,_=kdS.query(V[m]); d2,_=kdO.query(V[m])
        print('%s lower rim band rho %.1f-%.1f n %d | head->s20k p50 %.2f p90 %.2f | head->orig p50 %.2f p90 %.2f'%(nm,lo,hi,m.sum(),np.median(d1),np.percentile(d1,90),np.median(d2),np.percentile(d2,90)))
