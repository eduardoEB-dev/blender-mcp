# Generic ChubbyBeagle-ref cutter: python chubbybeagle_part_cutter.py <ref.npz> <out_prefix>
# ref.npz = v world, t, d (dist to PlushDog). Skin pushed out OFF mm, cut faces exact. One cutter per shell:
# <out_prefix>_<k>.npz, k = shell index by size (0 = biggest). Side printed (R = x > 240.714).
import numpy as np, os, sys
OFF=1.5; TH=0.05; CX=240.714
z=np.load(sys.argv[1]); V,T,D=z['v'],z['t'],z['d']; out=sys.argv[2]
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
lab=np.array([f(i) for i in range(len(V))]); fl=lab[T[:,0]]
roots,cnt=np.unique(fl,return_counts=True)
for k,root in enumerate(roots[np.argsort(-cnt)]):
    fm=fl==root; vid=np.unique(T[fm]); re=-np.ones(len(V),int); re[vid]=np.arange(len(vid))
    v=V[vid]; t=re[T[fm]]; d=D[vid]
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    skinf=d[t].max(1)<=TH
    def vn(mask):
        n=np.zeros_like(v)
        for q in range(3): np.add.at(n,t[mask,q],fn[mask])
        return n,np.linalg.norm(n,axis=1)
    ns,ls=vn(skinf); nc,lc=vn(~skinf)
    onskin=ls>0; oncut=lc>0
    ns[onskin]/=ls[onskin,None]; nc[oncut]/=lc[oncut,None]
    off=np.zeros_like(v); pure=onskin&~oncut; off[pure]=ns[pure]*OFF
    seam=onskin&oncut
    q_=ns[seam]-(ns[seam]*nc[seam]).sum(1)[:,None]*nc[seam]
    kk=np.maximum((q_*ns[seam]).sum(1),0.3); off[seam]=q_/kk[:,None]*OFF
    np.savez(f'{out}_{k}.npz',v=v+off,t=t)
    vol=np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6
    print(os.path.basename(out),k,'R' if v[:,0].mean()>CX else 'L','f',len(t),'skin f',skinf.sum(),'cut f',(~skinf).sum(),'vol mm3',round(vol,1),'bbox',v.min(0).round(1),v.max(0).round(1))
