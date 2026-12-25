"""feet 1/2: orig.npz + cur_*.npz -> feet_mod.npz (closed original solid below z 60, toes de-rippled, belly put on the approved smooth belly)"""
import sys,time,numpy as np; from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp
sys.path.insert(0,sys.path[0]); from fair import *
CUT=float(sys.argv[1]); t0=time.time(); z=np.load("orig.npz"); c,t=z["c"],z["t"]; u,P,T=sub(c,t,c[:,2]<92); cc,lab=connected_components(sp.coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(len(P),)*2),False); print("verts",len(P),"parts",cc,np.bincount(lab)[:6])
e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,::2]],1); ue,k=np.unique(e,axis=0,return_counts=True); fix=np.zeros(len(P)); fix[ue[k==1].ravel()]=1
X,Ns,C=fair(P,T,CUT,fix=fix); mv=np.linalg.norm(X-P,axis=1); print("fair",round(time.time()-t0),"s, move p50/95/99/max",np.percentile(mv,[50,95,99,100]).round(3))
# belly / feet split: random walk between seeds (belly z>50, feet z<14), links across sharp concave folds nearly closed
Co=C.tocoo(); fold=np.zeros(len(P)); np.maximum.at(fold,Co.row,Co.data); A,m,_=ops(P,T); A=A.tocoo(); cc=np.asarray(C[A.row,A.col]).ravel(); W=sp.coo_matrix((A.data*np.maximum(np.exp(-(np.maximum(cc,0)/.25)**2),1e-5),(A.row,A.col)),A.shape).tocsr(); W=(W+W.T)/2
s1=(P[:,2]>50)&(P[:,1]<62); s0=P[:,2]<14; f=1e3*(s1|s0); K=(lap(W)+sp.diags(f+1e-9)).tocsr(); q=solve(K,(1e3*s1)[:,None].astype(float),s1[:,None]*1.,1e-8)[:,0]; belly=q>.5
Td=cKDTree(X[~belly]); d=Td.query(X)[0]; d[~belly]=0
ed=T[(belly[T].any(1))&(~belly[T].all(1))].ravel(); print("belly/feet line z min/max",X[ed][:,2].min().round(1),X[ed][:,2].max().round(1),"unsure verts",((q>.1)&(q<.9)).sum(),"belly zmin",X[belly][:,2].min().round(1))
# original ball tail: same split, then flattened into a membrane over its root (lands on the belly when projected)
s1=(P[:,1]>84)&(abs(P[:,0]-461)<14); s0=(abs(P[:,0]-461)>30)|(P[:,2]<30)|(P[:,1]<40); f=1e3*(s1|s0); K=(lap(W)+sp.diags(f+1e-9)).tocsr(); tail=solve(K,(1e3*s1)[:,None].astype(float),s1[:,None]*1.,1e-8)[:,0]>.5
tr=np.where(tail)[0]; print("tail verts",len(tr),"box",P[tr].min(0).round(0),P[tr].max(0).round(0)); grow=tail.copy()
for _ in range(6): grow[A.col[grow[A.row]]]=True
U=lap(sp.coo_matrix((np.ones(len(A.row)),(A.row,A.col)),A.shape).tocsr()); g=np.where(grow)[0]; h=np.where(~grow)[0]; B_=-(U[g][:,h]@X[h]); X[g]=solve(U[g][:,g].tocsr(),B_,X[g],1e-6)
np.savez("feet_f1.npz",u=u,P=P,X=X,T=T,belly=belly,d=d,tail=grow)
