from lib2 import *
from scipy.spatial import cKDTree
D,V,PL=load_head(); c0,ax,b1,b2,R=frame()
dL,dR=D['v2'],D['v4']   # domes, same count
# fit reflection: try index correspondence
def fitref(A,B):
    # find plane n.x=d with B ~ A - 2(n.A-d)n ; n ~ normalize(mean(A-B))
    n=(A-B).mean(0); n/=np.linalg.norm(n); d=((A+B)/2@n).mean()
    M=A-2*((A@n-d)[:,None])*n; return n,d,np.linalg.norm(M-B,axis=1)
n,d,e=fitref(dL,dR); print('dome idx corr err med/max',np.median(e).round(3),e.max().round(3),'n',n.round(4),'d',round(d,3))
if np.median(e)>0.05:
    # no correspondence: iterate ICP-ish with nearest
    for it in range(30):
        M=dL-2*((dL@n-d)[:,None])*n; dist,j=cKDTree(dR).query(M); n,d,e=fitref(dL,dR[j])
    print('icp dome err med/max',np.median(e).round(3),e.max().round(3),'n',n.round(4),'d',round(d,3))
mir=lambda X: X-2*((X@n-d)[:,None])*n
for a,b,nm in [(1,3,'black/join'),(2,4,'dome')]:
    dist,_=cKDTree(D['v%d'%b]).query(mir(D['v%d'%a])); print(nm,'mirrorL->R surf dist med/p95/max',np.percentile(dist,[50,95,100]).round(3))
# head symmetry around EyeR: head verts in ring rho 0..12 around EyeR, theta -180..0 ; mirror head, distance to head
th,rho,h,_=polar(V,c0,ax,b1,b2,R)
T=[]
for f in PL:
    for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1]))
T=np.array(T)
# point-to-surface approx: dense sample head tris near mirror region
from numpy.random import default_rng
Vm=mir(V); cm=mir(c0[None])[0]
near=np.linalg.norm(Vm-c0,axis=1)<30   # head verts whose mirror lands near EyeR => EyeL surround
tn=near[T].all(1); TT=T[tn]
rng=default_rng(0); w=rng.dirichlet([1,1,1],size=(len(TT),6))
S=(Vm[TT][:,None,:,:]*w[...,None]).sum(2).reshape(-1,3)   # mirrored EyeL surface samples
kd=cKDTree(S)
for lo,hi in [(0,0.6),(0.6,2),(2,3.5),(3.5,6.5),(6.5,10)]:
    for tl,thh in [(-170,-120),(-120,-50)]:
        m=(rho>=lo)&(rho<hi)&(th>tl)&(th<thh)&(np.abs(h)<9)&(np.linalg.norm(V-c0,axis=1)<25)
        if m.sum()==0: continue
        dist,j=kd.query(V[m]); sg=np.einsum('ij,j->i',V[m]-S[j],ax)
        print('rho %4.1f-%4.1f th %4d..%4d n %4d  |d| med %.3f p95 %.3f  signed(ax) med %+.3f'%(lo,hi,tl,thh,m.sum(),np.median(dist),np.percentile(dist,95),np.median(sg)))
np.savez(SD+'mirror.npz',n=n,d=d)
