"""Ripple removal that keeps folds: implicit fairing (cut-off wavelength CUT mm) on the ORIGINAL mesh, links across sharp concave folds switched off."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
def sub(c,t,keepv):
    k=keepv[t].all(1); T=t[k]; u,i=np.unique(T,return_inverse=True); return u,c[u],i.reshape(-1,3)
def ops(P,T):
    n=len(P); I=[];J=[];W=[]
    for a,b,o in((0,1,2),(1,2,0),(2,0,1)):
        u=P[T[:,a]]-P[T[:,o]]; v=P[T[:,b]]-P[T[:,o]]; cr=np.linalg.norm(np.cross(u,v),axis=1); w=.5*np.clip((u*v).sum(1)/np.maximum(cr,1e-9),.02,5); I+=[T[:,a],T[:,b]];J+=[T[:,b],T[:,a]];W+=[w,w]
    A=sp.coo_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),(n,n)).tocsr(); f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); ar=np.linalg.norm(f,axis=1)/2; m=np.bincount(T.ravel(),np.repeat(ar/3,3),n); N=np.zeros((n,3))
    for k in range(3): np.add.at(N,T[:,k],f)
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; return A,np.maximum(m,1e-4),N
def lap(A): return sp.diags(np.asarray(A.sum(1)).ravel())-A
def solve(K,B,x0,tol=1e-7):
    d=1/K.diagonal(); M=sp.diags(d); out=np.empty_like(B)
    for k in range(B.shape[1]): out[:,k],info=sl.cg(K,B[:,k],x0=x0[:,k],rtol=tol,maxiter=6000,M=M); assert info==0,info
    return out
def folds(P,T,scale=1.0):
    """smoothed normals + curvature per link at `scale` mm: positive = concave"""
    A,m,N=ops(P,T); Ns=solve((sp.diags(m)+scale**2/2*lap(A)).tocsr(),N*m[:,None],N,1e-5); Ns/=np.linalg.norm(Ns,axis=1)[:,None]; A=A.tocoo(); d=P[A.col]-P[A.row]; L=np.maximum(np.linalg.norm(d,axis=1),1e-6); k=((Ns[A.col]-Ns[A.row])*d).sum(1)/L**2; return A,m,N,Ns,-k,L   # -k>0: concave
def fair(P,T,CUT=4.5,K0=.3,scale=1.0,fix=None):
    A,m,N,Ns,cc,L=folds(P,T,scale); c=np.exp(-(np.maximum(cc,0)/K0)**2); c=np.maximum(c,1e-3); Lc=lap(sp.coo_matrix((A.data*c,(A.row,A.col)),A.shape).tocsr()); lam=(CUT/(2*np.pi))**4
    f=np.zeros(len(P)) if fix is None else fix*1e4; X0=P.mean(0); K=(sp.diags(m*(1+f))+lam*Lc.T@sp.diags(1/m)@Lc).tocsr(); X=solve(K,(P-X0)*(m*(1+f))[:,None],P-X0)+X0
    return X,Ns,sp.coo_matrix((cc,(A.row,A.col)),A.shape).tocsr()
