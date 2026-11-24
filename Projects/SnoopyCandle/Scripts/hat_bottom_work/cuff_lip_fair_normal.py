import numpy as np
from scipy.spatial import cKDTree
d=np.load('cuff_edgework.npz'); v=d['v'].copy(); e=d['e']; L=np.load('lip_d.npz'); vn=L['vn']; flat=L['flat']; g=np.load('lip_geom.npz'); C=g['C']
dF=L['dF']; dN=np.zeros(len(v)); dN[flat]=cKDTree(v[~flat]).query(v[flat])[0]
s=np.where(flat,-dN,dF)
th=np.degrees(np.arctan2(v[:,1]-C[1],v[:,0]-C[0])); z=v[:,2]
def angd(a,b): return np.abs(((a-b+180)%360)-180)
pocket=(np.minimum(angd(th,70),angd(th,-170))<5)&(z>270)&(z<292)
band=(s>-0.5)&(s<1.8)&~pocket
w=np.where((s>=-0.2)&(s<=1.3),1.0,0.5)*band
el=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1); print('edge len median %.3f'%np.median(el))
idx=np.where(band)[0]; P=v[idx]; S=s[idx]; tr=cKDTree(P)
# tangent: grad s via local LSQ
nb=tr.query_ball_point(P,0.8)
T=np.zeros_like(P)
for k,lst in enumerate(nb):
    if len(lst)<4: continue
    D=P[lst]-P[k]; ds=S[lst]-S[k]
    gr=np.linalg.lstsq(D,ds,rcond=None)[0]; n=vn[idx[k]]; gr-=gr.dot(n)*n
    t=np.cross(n,gr); nt=np.linalg.norm(t)
    if nt>1e-9: T[k]=t/nt
prv=-np.ones(len(idx),int); nxt=-np.ones(len(idx),int)
nb2=tr.query_ball_point(P,1.2)
for k,lst in enumerate(nb2):
    if not T[k].any(): continue
    lst=np.array([j for j in lst if j!=k and abs(S[j]-S[k])<0.15])
    if len(lst)==0: continue
    a=(P[lst]-P[k])@T[k]
    m=a<-0.12
    if m.any(): prv[k]=lst[m][np.argmax(a[m])]
    m=a>0.12
    if m.any(): nxt[k]=lst[m][np.argmin(a[m])]
ok=(prv>=0)&(nxt>=0)
print('band verts',len(idx),'with prev+next',ok.sum())
W=w[idx]*ok
Q=P.copy()
for it in range(8):
    lam=0.45 if it%2==0 else -0.47
    tgt=0.5*(Q[np.maximum(prv,0)]+Q[np.maximum(nxt,0)])
    dl=(lam*W)[:,None]*(tgt-Q); nn=vn[idx]; Q=Q+(dl*nn).sum(1,keepdims=True)*nn
mv=np.linalg.norm(Q-P,axis=1)
print('moved (>0.001mm)',(mv>1e-3).sum(),'max %.3f p99 %.3f'%(mv.max(),np.percentile(mv[W>0],99)))
v2=v.copy(); v2[idx]=Q; np.save('cuff_lip_faired_n.npy',v2)
