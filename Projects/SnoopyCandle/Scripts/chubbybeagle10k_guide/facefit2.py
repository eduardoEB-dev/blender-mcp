import numpy as np, sys
sys.path.insert(0,'../under_eyeR_work'); from lib2 import *
from scipy.spatial import cKDTree
A=np.load('chubbybeagle10k_aligned.npz'); U,T=A['V'],A['T']
O=np.load('orig_pts.npz')['v']+np.array([700.382,-240.251,0])
D,V,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame(); M=np.load(SD+'mirror.npz'); n,d=M['n'],M['d']
cL=c0-2*((c0@n-d))*n
w=np.random.default_rng(0).dirichlet([1,1,1],size=(len(T),30)); S=(U[T][:,None]*w[...,None]).sum(2).reshape(-1,3); kdS=cKDTree(S)
kdO=cKDTree(O)
for nm,cc in (('EyeR',c0),('EyeL',cL)):
    m=(np.linalg.norm(V-cc,axis=1)<25)&(np.linalg.norm(V-cc,axis=1)>13)&(V[:,1]<-35)
    d1,_=kdS.query(V[m]); d2,_=kdO.query(V[m])
    print('%s skin ring 13-25 mm from eye centre n %d | head->10k p50 %.2f p90 %.2f | head->original p50 %.2f p90 %.2f'%(nm,m.sum(),np.median(d1),np.percentile(d1,90),np.median(d2),np.percentile(d2,90)))
# 10k vs original near face
mm=np.linalg.norm(S-(c0+cL)/2,axis=1)<45; d3,_=kdO.query(S[mm]); print('10k->original face area p50 %.2f p90 %.2f'%(np.median(d3),np.percentile(d3,90)))
