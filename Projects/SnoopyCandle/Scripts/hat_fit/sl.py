import numpy as np
X0,Y0,X1,Y1=360.,-96.,562.,82.; R=.1; NX=int(round((X1-X0)/R)); NY=int(round((Y1-Y0)/R))
def load(k): z=np.load(f"raw/{k}.npz"); return z["v"],z["t"]
def seg(v,t,z):
    d=v[:,2]-z; d=np.where(d==0,1e-9,d); q=d[t]; s=q>0; m=s.any(1)&~s.all(1); T=t[m]; Q=q[m]; s=s[m]
    lone=np.where(s.sum(1)==1,s.argmax(1),(~s).argmax(1)); r=np.arange(len(T)); a=T[r,lone]; b=T[r,(lone+1)%3]; c=T[r,(lone+2)%3]
    f=lambda p,q:v[p,:2]+(v[q,:2]-v[p,:2])*(d[p]/(d[p]-d[q]))[:,None]
    A,B=f(a,b),f(a,c); up=s[r,lone]; A2=np.where(up[:,None],A,B); B2=np.where(up[:,None],B,A); return A2,B2
def ras(v,t,z):
    A,B=seg(v,t,z); g=np.zeros((NY,NX+1),np.int32)
    if not len(A): return np.zeros((NY,NX),bool)
    ya=(A[:,1]-Y0)/R-.5; yb=(B[:,1]-Y0)/R-.5; lo=np.ceil(np.minimum(ya,yb)).astype(int); hi=np.ceil(np.maximum(ya,yb)).astype(int); n=hi-lo; i=np.repeat(np.arange(len(A)),n); 
    row=np.concatenate([np.arange(l,h) for l,h in zip(lo[n>0],hi[n>0])]) if n.sum() else np.zeros(0,int)
    f=(row-ya[i])/(yb[i]-ya[i]); x=A[i,0]+f*(B[i,0]-A[i,0]); c=np.clip(np.ceil((x-X0)/R-.5).astype(int),0,NX); np.add.at(g,(row,c),np.where(yb[i]>ya[i],1,-1)); return np.cumsum(g,1)[:,:NX]!=0
ZS=np.arange(258.125,272,.25)
