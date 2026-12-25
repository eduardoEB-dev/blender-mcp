"""feet 3/4: carry the shift to the approved belly smoothly (thin-plate) from 7.5 mm away down to zero at the fold. venv python"""
import sys,numpy as np,scipy.sparse as sp; sys.path.insert(0,sys.path[0]); from fair import *
import scipy.sparse.linalg as sl
z=np.load("feet_f1.npz"); q=np.load("feet_f2.npz"); X=z["X"]; T=z["T"]; b=z["belly"]; d=z["d"]; P=z["P"]; D=q["H"]-X; known=np.zeros(len(X),bool); known[q["I"]]=True; free=b&~known&(P[:,2]<56)
A,m,_=ops(X,T); L=lap(A); keep=free.copy(); A_=A.tocoo()
for _ in range(3): k2=keep.copy(); k2[A_.col[keep[A_.row]]]=True; keep=k2
g=np.where(keep)[0]; S=L[g][:,g].tolil(); As=A[g][:,g]; Ls=lap(As); K=(Ls.T@sp.diags(1/m[g])@Ls); f=free[g]; fi=np.where(f)[0]; hi=np.where(~f)[0]; Dg=D[g].copy(); Dg[~known[g]]=0; Y=sl.spsolve(K[fi][:,fi].tocsc(),-(K[fi][:,hi]@Dg[hi])); D2=np.zeros_like(D); D2[known]=D[known]; D2[g[fi]]=Y
print("free",len(fi),"shift at known p50/95",np.percentile(np.linalg.norm(D[known],axis=1),[50,95]).round(2),"in band max",np.linalg.norm(Y,axis=1).max().round(2)); X=X+D2
# leftover fur streaks on the belly band only (.8 mm off the fold and further): long-wave fairing, everything else fixed
f=(b&~known&(d>.8)&(P[:,2]<56))[g]; fi=np.where(f)[0]; hi=np.where(~f)[0]; lam=(14/(2*np.pi))**4; Kb=(sp.diags(m[g])+lam*K).tocsr(); Xn=sl.spsolve(Kb[fi][:,fi].tocsc(),m[g][fi][:,None]*X[g[fi]]-Kb[fi][:,hi]@X[g[hi]]); mv=np.linalg.norm(Xn-X[g[fi]],axis=1); print("belly band fairing p50/95/max",np.percentile(mv,[50,95,100]).round(3)); X[g[fi]]=Xn
np.savez("feet_f3.npz",X=X)
