import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
S=sys.argv[sys.argv.index('--')+1]
d=np.load(S+'/orig.npz'); V,F=d['V'],d['F']
bm=bmesh.new(); vv=[bm.verts.new(p) for p in V]; dup=0
for t in F:
    try: bm.faces.new([vv[i] for i in t])
    except ValueError: dup+=1
print('orig dup',dup,'bad',sum(1 for x in bm.edges if not x.is_manifold))
for x in bm.edges:
    if not x.is_manifold: print('OB',len(x.link_faces),np.round(x.verts[0].co[:],2))
for cc in [(213.7,0.7,140.6)]:
    m=np.linalg.norm(V[F].mean(1)-cc,axis=1)<3; sub=F[m]
    t=BVHTree.FromPolygons(V.tolist(),sub.tolist()); print('orig self pairs near',cc,len([1 for i,j in t.overlap(t) if i<j and not set(sub[i])&set(sub[j])]))
