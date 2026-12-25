# Arm cutters from ChubbyBeagle 3MF ref arms (obj id6 = Bambu obj 5, 2 shells): skin pushed out OFF mm, cut faces exact.
# In chubbybeagle_arm_work/armref.npz (v world, t, d = dist to PlushDog). Out chubbybeagle_arm_work/cutter_{R,L}.npz (R = x > dog center 240.714, like PlushEarR)
import numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,'chubbybeagle_arm_work')
OFF=1.5; TH=0.05; CX=240.714
z=np.load(os.path.join(W,'armref.npz')); V,T,D=z['v'],z['t'],z['d']
p=np.arange(len(V))
def f(x):
    r=x
    while p[r]!=r: r=p[r]
    while p[x]!=r: p[x],x=r,p[x]
    return r
for a,c in [(0,1),(1,2)]:
    for i,j in zip(T[:,a],T[:,c]):
        ri,rj=f(i),f(j)
        if ri!=rj: p[ri]=rj
lab=np.array([f(i) for i in range(len(V))])
for root in np.unique(lab[T[:,0]]):
    fm=lab[T[:,0]]==root; vid=np.unique(T[fm]); re=-np.ones(len(V),int); re[vid]=np.arange(len(vid))
    v=V[vid]; t=re[T[fm]]; d=D[vid]
    side='R' if v[:,0].mean()>CX else 'L'
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    skinf=d[t].max(1)<=TH
    def vn(mask):
        n=np.zeros_like(v)
        for k in range(3): np.add.at(n,t[mask,k],fn[mask])
        return n,np.linalg.norm(n,axis=1)
    ns,ls=vn(skinf); nc,lc=vn(~skinf)
    onskin=ls>0; oncut=lc>0
    ns[onskin]/=ls[onskin,None]; nc[oncut]/=lc[oncut,None]
    off=np.zeros_like(v); pure=onskin&~oncut; off[pure]=ns[pure]*OFF
    seam=onskin&oncut
    q=ns[seam]-(ns[seam]*nc[seam]).sum(1)[:,None]*nc[seam]
    k=np.maximum((q*ns[seam]).sum(1),0.3); off[seam]=q/k[:,None]*OFF
    np.savez(os.path.join(W,f'cutter_{side}.npz'),v=v+off,t=t)
    vol=np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6
    print(side,'v',len(v),'skin f',skinf.sum(),'cut f',(~skinf).sum(),'seam v',seam.sum(),'ref vol mm3',round(vol,1),'bbox',v.min(0).round(1),v.max(0).round(1))
