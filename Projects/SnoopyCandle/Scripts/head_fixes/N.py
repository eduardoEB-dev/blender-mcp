# nick targets: fill damaged theta window from clean skin either side
import numpy as np
from scipy.interpolate import RBFInterpolator as RBF
m=np.load("fix/nk.npz"); T=np.degrees(m["TH"]); Z=m["Z"]; s=np.load("fix/S.npz"); X,Y,N,F=s["X"],s["Y"],s["N"],s["F"]; o={}; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
XX,YY=np.meshgrid(X,Y,indexing="ij"); TT=np.degrees(np.arctan2(YY,XX-460))%360; RR=np.hypot(XX-460,YY)
for nm,w0,w1,d0,d1 in(("R",322,342,327.5,334.5),("L",203,223,210.,217.)):
    for k,z0,z1 in(("head",168.2,172.6),("body",164.5,168.95)):
        i=(T>=w0)&(T<=w1); j=(Z>=z0)&(Z<=z1); R=m[k][i][:,j]; t,z=T[i],Z[j]; g=np.abs(np.gradient(R,axis=1))/.1; ok=np.isfinite(R)&(R>50)&(g<4)&((t[:,None]<d0)|(t[:,None]>d1)|((z[None]>171.2) if k=="head" else (z[None]<166.)))
        if k=="body": # stay off the rounded top edge
            for q in range(len(t)): e=np.where(R[q]>R[q].max()-3)[0]; e=np.where(np.isfinite(R[q])&(g[q]<2))[0]; ok[q,max(e.max()-2,0):]=False
        A,C=np.meshgrid(t*.95,z,indexing="ij"); I=np.argwhere(ok); I=I[np.random.default_rng(0).permutation(len(I))[:2600]]; f=RBF(np.c_[A[I[:,0],I[:,1]],C[I[:,0],I[:,1]]],R[I[:,0],I[:,1]],smoothing=2.)
        E=f(np.c_[A.ravel(),C.ravel()]).reshape(A.shape); w=(ss((t-(d0-3))/3)*ss((d1+3-t)/3))[:,None]; base=np.where(np.isfinite(R)&(R>50),R,E); o[f"{nm}_{k}"]=base*(1-w)+E*w; o[f"{nm}_{k}_z"]=z; o[nm+"_t"]=t
        print(nm,k,"move p50/95/max",np.nanpercentile(np.abs((o[f"{nm}_{k}"]-R)[ (np.abs(R-E)<3)]),[50,95,100]).round(2),"fit err outside",np.abs((E-R)[ok]).max().round(3))
    q=F&(TT>w0-1)&(TT<w1+1)&(RR>47); x,y=XX[q]-460,YY[q]; P=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1); c=np.linalg.lstsq(P(x,y),N[q],rcond=None)[0]; print(nm,"interface fit err",np.abs(P(x,y)@c-N[q]).max().round(3)); o[nm+"_c"]=c
np.savez("fix/N.npz",**o)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
f,a=p.subplots(2,4,figsize=(30,12))
for i,nm in enumerate("RL"):
    for j,k in enumerate(("head","body")):
        t,z=o[nm+"_t"],o[f"{nm}_{k}_z"]; Q=m[k][(T>=t[0])&(T<=t[-1])][:,(Z>=z[0]-.01)&(Z<=z[-1]+.01)]
        for q,D in enumerate((Q,o[f"{nm}_{k}"])): x=a[i,2*j+q]; g=np.gradient(D,axis=0); u=x.pcolormesh(t,z,g.T,cmap="jet",vmin=-.12,vmax=.12); x.set_title(nm+k+(" old" if q==0 else " new")+" dr/dtheta")
p.tight_layout(); p.savefig("fix/N.png",dpi=48)
