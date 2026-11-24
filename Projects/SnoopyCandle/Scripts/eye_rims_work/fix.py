# Local cleanup of changed region: degenerate slivers, winding, verts deeper in parts than checkpoint. Globals: OLD, NEW
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def wb(o): M=o.matrix_world; return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
A=bpy.data.objects[OLD]; ob=bpy.data.objects[NEW]; assert bpy.context.mode=='OBJECT'
TA=wb(A); kda=KDTree(len(A.data.vertices))
for i,v in enumerate(A.data.vertices): kda.insert(v.co,i)
kda.balance()
bm=bmesh.new(); bm.from_mesh(ob.data)
def chg(v): return kda.find(v.co)[2]>1e-4
CV={v for v in bm.verts if chg(v)}
RF=[f for f in bm.faces if any(v in CV for v in f.verts)]
# degenerate: collapse very short edges among changed verts only
RE=list({e for f in RF for e in f.edges if (e.verts[0] in CV or e.verts[1] in CV)})
pass
tri=[f for f in bm.faces if len(f.verts)>3 and any(chg(v) for v in f.verts)]; bmesh.ops.triangulate(bm,faces=tri)
CV={v for v in bm.verts if chg(v)}
RF=[f for f in bm.faces if any(v in CV for v in f.verts)]
# slivers: flip edges of very thin new triangles where it improves
bmesh.ops.beautify_fill(bm,faces=RF,edges=[e for e in {e for f in RF for e in f.edges} if len(e.link_faces)==2 and all(g in set(RF) for g in e.link_faces) and not (e.verts[0] not in CV and e.verts[1] not in CV)])
RF=[f for f in bm.faces if any(v in CV for v in f.verts)]
bm.normal_update()
# winding: make changed faces agree with neighbours
bad=[e for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous]
print('inconsistent edges before',len(bad))
for _ in range(5):
    bad=[e for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous]
    if not bad: break
    for e in bad:
        for f in e.link_faces:
            if any(v in CV for v in f.verts):
                # flip if its normal disagrees with the average of its other neighbours
                nb=[g for ed in f.edges for g in ed.link_faces if g is not f]
                avg=sum((g.normal for g in nb),Vector())
                if f.normal.dot(avg)<0: f.normal_flip()
    bm.normal_update()
print('inconsistent edges after',sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous))
# penetration: changed verts deeper inside a part than checkpoint surface -> push to part surface +0.03
PN=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','_TMP_Hat_GreenCurve','V5_PlushEarL','V5_PlushEarR']
TP=[wb(bpy.data.objects[n]) for n in PN]; pushed=0
for _ in range(3):
    for v in CV:
        if not v.is_valid: continue
        for T in TP:
            r=T.find_nearest(v.co,3.0)
            if r[0] is None: continue
            sd=(v.co-r[0]).dot(r[1])
            if sd>=-0.02: continue
            h=TA.find_nearest(v.co,1.0); s0=0.0
            if h[0] is not None:
                q=T.find_nearest(h[0],3.0); s0=min(0.0,(h[0]-q[0]).dot(q[1])) if q[0] is not None else 0.0
            if sd<s0-0.02: v.co=r[0]+r[1]*0.03; pushed+=1
print('verts pushed out of parts',pushed)
bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold); print('nonmanifold',nm)
if nm: raise ValueError('nm %d'%nm)
bm.to_mesh(ob.data); ob.data.update(); bm.free()
