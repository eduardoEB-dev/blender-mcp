# Per-face degenerate fix on _EyeRFit: needle -> collapse short edge, cap -> rotate long edge; each reverted if manifold/crossing/normal check fails. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FIT='_TMP_Head_V5SmoothEyes_EyeRFit'; C0=Vector((479.07,-53.40,245.14)); RAD=24.0
fit=bpy.data.objects[FIT]; M=fit.matrix_world
def isloc(bm_v): return (M@bm_v.co-C0).length<RAD
def ncross(bm):
    LF=[f for f in bm.faces if all(isloc(v) for v in f.verts)]
    fl=[[v.index for v in f.verts] for f in LF]; bm.verts.index_update()
    fl=[[v.index for v in f.verts] for f in LF]
    T=BVHTree.FromPolygons([M@v.co for v in bm.verts],fl); return sum(1 for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j]))
def degs(bm): return [f for f in bm.faces if all(isloc(v) for v in f.verts) and f.calc_area()<1e-7]
bm=bmesh.new(); bm.from_mesh(fit.data)
print('start degenerate',len(degs(bm)),'crossings',ncross(bm))
done=0; failed=[]
for k in range(60):
    D=[f for f in degs(bm) if not any((f.calc_center_median()-c).length<1e-4 for c in failed)]
    if not D: break
    f=D[0]; cen=f.calc_center_median().copy(); bm.normal_update()
    nb=[g for v in f.verts for g in v.link_faces if g!=f]; n0=sum((g.normal*g.calc_area() for g in nb),Vector()).normalized()
    es=sorted(f.edges,key=lambda e:e.calc_length()); short,long_=es[0],es[-1]; needle=short.calc_length()<0.25*long_.calc_length()
    sv=[e.index for e in (short,long_)]; bm.edges.index_update(); sv=(short.index,long_.index)
    bk=bm.copy(); bk.edges.ensure_lookup_table()
    if needle: bmesh.ops.collapse(bk,edges=[bk.edges[sv[0]]],uvs=False)
    else:
        if bmesh.utils.edge_rotate(bk.edges[sv[1]],True) is None: bk.free(); failed.append(cen); continue
    bk.normal_update()
    ok=all(e.is_manifold for e in bk.edges if (e.verts[0].co-cen).length<0.05)
    ok=ok and not any(g.normal.dot(n0)<0 for g in bk.faces if (g.calc_center_median()-cen).length<0.03)
    if ok and ncross(bk)==0: bm.free(); bm=bk; done+=1
    else: bk.free(); failed.append(cen)
bm.normal_update()
print('fixed %d, remaining degenerate %d, nonmanifold %d, crossings %d'%(done,len(degs(bm)),sum(1 for e in bm.edges if not e.is_manifold),ncross(bm)))
bm.to_mesh(fit.data); bm.free(); fit.data.update()
