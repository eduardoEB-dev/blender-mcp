"""Step 13 (2/3): put skin points on a local quadratic fit of the skin itself (shape kept, ribs/facets gone). venv python t2_mls.py sigma_tail sigma_ring"""
import sys,numpy as np
from scipy.spatial import cKDTree
s1,s2=map(float,sys.argv[1:3]); rng=np.random.default_rng(1); R=lambda p:p[:,1]-(65.5+.2*(p[:,2]-45)); ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
F={n:np.load(f"t_{n}.npz") for n in("V5_PlushTail","V5_Body","V5_PlushFeet")}
def samp(p,t,keep,dens):
    v=p[t]; c=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); a=np.linalg.norm(c,axis=1)/2; n=c/np.maximum(2*a,1e-12)[:,None]; k=keep&(a>1e-9); v,a,n=v[k],a[k],n[k]; i=rng.choice(len(a),int(a.sum()*dens),p=a/a.sum()); u=rng.random((len(i),2)); f=u.sum(1)>1; u[f]=1-u[f]; return v[i,0]+u[:,:1]*(v[i,1]-v[i,0])+u[:,1:]*(v[i,2]-v[i,0]),n[i]
def mls(q,S,NS,sg,ref=None):
    T=cKDTree(S); out=q.copy(); N=np.zeros_like(q)
    for i,ids in enumerate(T.query_ball_point(q,2.6*sg,workers=8)):
        ids=np.array(ids); d=S[ids]-q[i]; w=np.exp(-.5*(d**2).sum(1)/sg**2); n=(w[:,None]*NS[ids]).sum(0)
        for _ in range(2): n/=np.linalg.norm(n); g=NS[ids]@n>.35; n=((w*g)[:,None]*NS[ids]).sum(0)
        n/=np.linalg.norm(n); a=np.cross(n,[1,0,0] if abs(n[0])<.8 else [0,1,0]); a/=np.linalg.norm(a); b=np.cross(n,a); x,y,h=d@a/sg,d@b/sg,d@n; W=np.sqrt(w*g); A=np.c_[np.ones(len(x)),x,y,x*x,x*y,y*y]; c=np.linalg.lstsq(A*W[:,None],h*W,rcond=1e-6)[0]; out[i]+=n*c[0]; N[i]=n
    return out,N
f=F["V5_PlushTail"]; p=f["p"]; t=f["t"]; ce=p[t].mean(1); S,NS=samp(p,t,R(ce)>.15,14); r=R(p); w=ss((r-.25)/1.2)*(r>.25); i=np.where(w>0)[0]; q1,_=mls(p[i],S,NS,s1); q0,_=mls(p[i],S,NS,.9); k=ss((r[i]-2.)/3.5)[:,None]; mv=(q1*k+q0*(1-k))-p[i]; L=np.linalg.norm(mv,axis=1); cp=.12+.4*k[:,0]; mv*=np.minimum(1,cp/np.maximum(L,1e-9))[:,None]; new=p.copy(); new[i]+=w[i,None]*mv; m=np.linalg.norm(new-p,axis=1)[i]; print("tail pts",len(i),"move p50/95/99/max",np.percentile(m,[50,95,99,100]).round(3)); np.savez("n_V5_PlushTail.npz",p=new)
# ring round the seat, body + feet together
TP=cKDTree(samp(p,t,np.abs(R(ce))<1.2,60)[0]); C=np.array([462,-11,75.]); SS=[]
for n in("V5_Body","V5_PlushFeet"):
    f=F[n]; P,T=f["p"],f["t"]; c=P[T].mean(1); k=(np.abs(c[:,0]-461)<28)&(c[:,1]>45)&(c[:,2]>30)&(c[:,2]<95); T=T[k]; v=P[T]; nn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; u=v.mean(1)-C; u/=np.linalg.norm(u,axis=1)[:,None]
    pk=(R(v.mean(1))<-3)&(np.abs(v.mean(1)[:,0]-461)<13)&(v.mean(1)[:,2]>50); SS.append(samp(P,T,((nn*u).sum(1)>.5)&~pk,14))
S=np.concatenate([a[0] for a in SS]); NS=np.concatenate([a[1] for a in SS])
for n in("V5_Body","V5_PlushFeet"):
    f=F[n]; P=f["p"]; d=TP.query(P)[0]; w=f["k"]*ss((d-.1)/.6)*ss((5.5-d)/2.); i=np.where(w>0)[0]; new=P.copy()
    if len(i):
        q,_=mls(P[i],S,NS,s2); new[i]+=w[i,None]*(q-P[i]); r=np.abs(P[:,2]-45)<2e-3; new[r,2]=P[r,2]; new[~r&(w>0),2]=np.maximum(new[~r&(w>0),2],45.002) if n=="V5_Body" else np.minimum(new[~r&(w>0),2],44.998); m=np.linalg.norm(new-P,axis=1)[i]; print(n,"pts",len(i),"move p50/95/max",np.percentile(m,[50,95,100]).round(3))
    np.savez(f"n_{n}.npz",p=new)
