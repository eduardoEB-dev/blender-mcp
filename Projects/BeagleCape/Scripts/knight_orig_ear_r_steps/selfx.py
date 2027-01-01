import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/ear_final.npz'); V,F=d['V'],d['F']; nskin=int(d['nskin'])
nS=len(np.load(S+"/S_trim.npz")["F"])
kind=np.r_[np.zeros(nskin,int),np.ones(len(F)-nskin,int)]  # bridge order unknown: classify by vertex origin later
t=BVHTree.FromPolygons(V.tolist(),F.tolist()); pr=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
f=np.load(S+'/frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
cen=np.array([V[F[i]].mean(0) for i,j in pr]); q=cen-c
ab=np.c_[q@a,q@b,q@n]
print('pairs',len(pr)); 
import collections
cl=collections.Counter((int(round(x[0]/3))*3,int(round(x[1]/3))*3) for x in ab); print(sorted(cl.items(),key=lambda x:-x[1])[:12])
# types: face index ranges: skin [0,nskin), S [nskin,nskin+nS), bridge rest
def ty(i): return 'skin' if i<nskin else ('S' if i<nskin+nS else 'bridge')
print(collections.Counter(tuple(sorted((ty(i),ty(j)))) for i,j in pr))
