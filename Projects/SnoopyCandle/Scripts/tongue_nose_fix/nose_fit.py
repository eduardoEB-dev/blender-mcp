import numpy as np
from scipy.spatial import cKDTree
np.set_printoptions(precision=2,suppress=True,linewidth=200)
h=np.load("fd_V5_Head.npz");c,t=h["c"],h["t"];n=np.load("head_new.npz")["c"];q=np.load("fd__TMP_V5_PlushNose_BackSmooth.npz")
v=q["c"][q["t"]];N=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);N/=np.linalg.norm(N,axis=1)[:,None];K=cKDTree(v.mean(1))
def sd(p): d,i=K.query(p,6); return ((p[:,None]-v.mean(1)[i])*N[i]).sum(2).mean(1),d[:,0]
k=np.where((abs(c[:,0]-462.8)<30)&(c[:,1]<-52)&(abs(c[:,2]-223.3)<25))[0];s0,d0=sd(c[k]);s1,d1=sd(n[k]);mv=np.linalg.norm(n[k]-c[k],axis=1)
V=np.zeros_like(c);f=np.cross(c[t[:,1]]-c[t[:,0]],c[t[:,2]]-c[t[:,0]])
for a in range(3):np.add.at(V,t[:,a],f)
V/=np.linalg.norm(V,axis=1)[:,None]+1e-12
near=d0<1.5;print("pocket verts",near.sum(),"old gap p5/50/95",np.percentile(s0[near&(s0<.6)],[5,50,95]))
b=(s1<-.03)&(d1<2);print("verts inside nose now",b.sum(),"were gap",np.percentile(s0[b],[0,50,100]),"moved",np.percentile(mv[b],[5,50,95]))
el=np.hypot((c[k][:,0]-462.8)/12.6,(c[k][:,2]-223.3)/8.2);print("their ellipse radius",np.percentile(el[b],[0,50,100]),"normal y",np.percentile(V[k][b][:,1],[0,25,50,75,100]),"y",np.percentile(c[k][b][:,1],[0,50,100]))
# rim position: verts with d0<.4 and normal mostly outward
e=(d0<.5)&(V[k][:,1]<-.6);print("edge skin verts",e.sum(),"el",np.percentile(el[e],[0,5,50,95,100]),"moved",np.percentile(mv[e],[50,95,100]))
