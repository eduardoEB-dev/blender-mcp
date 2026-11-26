# Duplicate approved _EyesMirror -> _EyesMirrorClean; list zero-area faces near both eyes; fix each locally (needle: collapse short edge; cap: rotate long edge),
# accepted only if manifold, no new crossings within 3 mm, no neighbour flips, and moved verts stay within 1e-3 mm of approved surface. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
A='_TMP_Head_V5SmoothEyes_EyesMirror'; N='_TMP_Head_V5SmoothEyes_EyesMirrorClean'
a=bpy.data.objects[A]; old=bpy.data.objects.get(N)
if old: m=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
o=a.copy(); o.data=a.data.copy(); o.name=N; o.data.name=N
for c in a.users_collection: c.objects.link(o)
a.hide_set(True); o.hide_set(False)
TA=BVHTree.FromPolygons([v.co.copy() for v in a.data.vertices],[tuple(p.vertices) for p in a.data.polygons])
bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
def near(p): return min((p-C0L).length,(p-C0).length)<28
def degs(b): return [f for f in b.faces if f.calc_area()<1e-7 and near(f.calc_center_median())]
def ncross(b,c):
    b.verts.index_update(); LF=[f for f in b.faces if (f.calc_center_median()-c).length<3]; fl=[[v.index for v in f.verts] for f in LF]
    T=BVHTree.FromPolygons([v.co for v in b.verts],fl); return sum(1 for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j]))
D=degs(bm)
print('zero-area faces near eyes: %d'%len(D))
for f in D:
    c=f.calc_center_median(); es=sorted(e.calc_length() for e in f.edges)
    print('  at (%.2f,%.2f,%.2f) rL %.2f rR %.2f edges %s'%(c.x,c.y,c.z,(c-C0L).length,(c-C0).length,[round(x,4) for x in es]))
done=0; failed=[]
for k in range(40):
    Dl=[f for f in degs(bm) if not any((f.calc_center_median()-q).length<1e-4 for q in failed)]
    if not Dl: break
    f=Dl[0]; cen=f.calc_center_median().copy()
    nb=[g for v in f.verts for g in v.link_faces if g!=f and g.calc_area()>1e-7]; n0=sum((g.normal*g.calc_area() for g in nb),Vector()).normalized()
    es=sorted(f.edges,key=lambda e:e.calc_length()); needle=es[0].calc_length()<0.25*es[-1].calc_length()
    bm.edges.index_update(); si,li=es[0].index,es[-1].index; c0=ncross(bm,cen)
    bk=bm.copy(); bk.edges.ensure_lookup_table()
    if needle: bmesh.ops.collapse(bk,edges=[bk.edges[si]],uvs=False)
    elif bmesh.utils.edge_rotate(bk.edges[li],True) is None: bk.free(); failed.append(cen); print('  rotate impossible'); continue
    bk.normal_update()
    loc=[g for g in bk.faces if (g.calc_center_median()-cen).length<0.05]
    ok=all(e.is_manifold for e in bk.edges if (e.verts[0].co-cen).length<0.1)
    ok=ok and not any(g.normal.dot(n0)<0 for g in loc if g.calc_area()>1e-7)
    dev=max((TA.find_nearest(v.co,1)[3] for g in loc for v in g.verts),default=0)
    ok=ok and dev<1e-3 and ncross(bk,cen)<=c0
    print('  %s at rL %.2f: %s (surface dev %.1e)'%('collapse' if needle else 'rotate',(cen-C0L).length,'OK' if ok else 'rejected',dev))
    if ok: bm.free(); bm=bk; done+=1
    else: bk.free(); failed.append(cen)
bm.normal_update()
print('fixed %d, remaining zero-area near eyes %d, nonmanifold %d open %d winding %d'%(done,len(degs(bm)),sum(not e.is_manifold for e in bm.edges),sum(e.is_boundary for e in bm.edges),sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)))
bm.to_mesh(o.data); bm.free(); o.data.update()
