import bpy, bmesh, numpy as np, sys, collections
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]; fn=sys.argv[sys.argv.index('--')+2]
d=np.load(S+'/'+fn); V,F=d['V'],d['F']; nskin=int(d['nskin']); nS=int(d['nS'])
bm=bmesh.new(); vv=[bm.verts.new(p) for p in V]
fl=0
for t in F:
    try: bm.faces.new([vv[i] for i in t])
    except ValueError: fl+=1
bm.edges.ensure_lookup_table(); bad=sum(1 for e in bm.edges if not e.is_manifold)
print('dup faces',fl,'bad edges',bad)
t=BVHTree.FromPolygons(V.tolist(),F.tolist()); pr=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
def ty(i): return 'skin' if i<nskin else ('S' if i<nskin+nS else 'strip')
print('self pairs',len(pr),collections.Counter(tuple(sorted((ty(i),ty(j)))) for i,j in pr))
f=np.load(S+'/frame.npz'); c,a,b=f['c'],f['a'],f['b']
q=np.array([V[F[i]].mean(0) for i,j in pr])-c if pr else np.zeros((0,3))
print(sorted(collections.Counter((int(round(x@a/3))*3,int(round(x@b/3))*3) for x in q).items(),key=lambda x:-x[1])[:10])
