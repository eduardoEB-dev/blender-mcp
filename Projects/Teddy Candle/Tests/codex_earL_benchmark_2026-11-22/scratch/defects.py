from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
a=np.load(root/'scratch/shells.npz')
v=a['v']; ring=a['ring']
for k in ('ear','head'):
    f=a[k]
    directed=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    edges,inv,n=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
    print(k,'overfull',sum(n>2),'boundary',sum(n==1))
    nearby=(np.linalg.norm(v[edges].mean(1)-a['c'],axis=1)<14)
    for i in np.flatnonzero(nearby & (n>2)):
        print('overfull',edges[i],n[i],v[edges[i]].mean(0))
        for face in f[np.flatnonzero(inv==i)//3]:
            print(face, v[face].tolist())
    print('ear base boundary edges:',sum((n==1)&nearby))

