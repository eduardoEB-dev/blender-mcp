import pickle; from lib2 import *
D,V,PL=load_head(); c0,ax,b1,b2,R=frame(); P=pickle.load(open(SD+'patch_f.pkl','rb'))
V2=np.vstack([V,P['EBV'],P['NP']]); T=P['T']; nV=len(V)+len(P['EBV'])
n=np.cross(V2[T[:,1]]-V2[T[:,0]],V2[T[:,2]]-V2[T[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]
E=edges_of(T,range(len(T))); th,rho,h,_=polar(V2[T].mean(1),c0,ax,b1,b2,R)
nb=(T<nV).sum(1)  # boundary verts per tri
rows=[]
for e,fs in E.items():
    if len(fs)==2:
        a=np.degrees(np.arccos(np.clip(n[fs[0]]@n[fs[1]],-1,1))); rows.append((a,rho[fs].mean(),th[fs].mean(),max(nb[fs]), int(e[0]<nV)+int(e[1]<nV)))
A=np.array(rows); print('interior edges',len(A))
for lo,hi in ((0,.3),(.3,.6),(.6,1),(1,1.5),(1.5,2.5),(2.5,4)):
    m=(A[:,1]>=lo)&(A[:,1]<hi); print('rho %.1f-%.1f n %4d p50 %4.1f p95 %4.1f max %4.1f'%(lo,hi,m.sum(),*np.percentile(A[m,0],[50,95,100])))
for k in (0,1,2):
    m=A[:,4]==k; print('edge w/ %d boundary verts n %4d p50 %4.1f p95 %4.1f'%(k,m.sum(),*np.percentile(A[m,0],[50,95])))
big=A[A[:,0]>8]; print('edges >8 deg',len(big)); print(np.round(big[np.argsort(-big[:,0])][:25],1))
