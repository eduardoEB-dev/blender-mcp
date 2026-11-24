import numpy as np,collections
d=np.load('h4_reg.npz');V=d['V'];T=d['T']
E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);S=np.sort(E,1);u,inv,cn=np.unique(S,axis=0,return_inverse=True,return_counts=True)
c=np.array([423.5,20.5,96.6]);bm=(cn[inv]==1)&(np.linalg.norm(V[E[:,0]]-c,axis=1)<8)
B=E[bm]  # directed half-edges
nx=collections.defaultdict(list)
for a,b in B: nx[a].append(b)
print('multi-out verts',{k:v for k,v in nx.items() if len(v)>1})
L=np.linalg.norm(V[B[:,0]]-V[B[:,1]],axis=1);print('edge len max',L.max().round(2),'sum',L.sum().round(1), 'long',(L>1.5).sum())
for (a,b),l in zip(B,L):
    if l>1.5: print(a,b,round(l,2),V[a].round(2),V[b].round(2))
# faces on long edges
for (a,b),l in zip(B,L):
    if l>1.5:
        f=[t for t in T if a in t and b in t];print(' face',f, [np.linalg.norm(np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]))/2 for t in f])
