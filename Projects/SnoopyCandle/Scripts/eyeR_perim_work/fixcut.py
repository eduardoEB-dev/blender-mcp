# v2 conservative. Local cleanup on _EyeRFit (<24mm): coplanar sliver flips, tiny-edge collapse (link condition), crossing relax (smooth + reproject to grown cutter). NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FIT='_TMP_Head_V5SmoothEyes_EyeRFit'; C0=Vector((479.07,-53.40,245.14)); RAD=24.0
fit=bpy.data.objects[FIT]; M=fit.matrix_world; Mi=M.inverted()
def wbvh(o):
    Mo=o.matrix_world; return BVHTree.FromPolygons([Mo@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
TC=[wbvh(bpy.data.objects[n]) for n in ('_CUT_EyeR_JoinG','_CUT_EyeR_DomeG')]
bm=bmesh.new(); bm.from_mesh(fit.data)
def isloc(v): return (M@v.co-C0).length<RAD
def q(f):
    a=f.calc_area(); L=max(e.calc_length() for e in f.edges); return 4*a/(math.sqrt(3)*L*L) if L>0 else 0
def tq(p,r,s):
    ar=((r-p).cross(s-p)).length/2; L=max((r-p).length,(s-r).length,(p-s).length); return 4*ar/(math.sqrt(3)*L*L) if L>0 else 0
def stats(tag):
    bm.normal_update(); L=[f for f in bm.faces if all(isloc(v) for v in f.verts)]
    print('%s: sliver(q<0.02) %d degenerate(area<1e-7) %d folds %d nonmanifold %d'%(tag,sum(q(f)<0.02 for f in L),sum(f.calc_area()<1e-7 for f in L),
      sum(1 for e in bm.edges if len(e.link_faces)==2 and isloc(e.verts[0]) and e.link_faces[0].normal.dot(e.link_faces[1].normal)<-0.5),sum(1 for e in bm.edges if not e.is_manifold)))
def crossings():
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    LF=[f for f in bm.faces if all(isloc(v) for v in f.verts)]
    vs=[M@v.co for v in bm.verts]; fl=[[v.index for v in f.verts] for f in LF]
    T=BVHTree.FromPolygons(vs,fl); P=T.overlap(T)
    return [(LF[i],LF[j]) for i,j in P if i<j and not set(fl[i])&set(fl[j])]
stats('start')
oncut=set(v.index for v in bm.verts if isloc(v) and any(T.find_nearest(M@v.co,0.003)[0] is not None for T in TC))
def flips():
    n=0
    for e in [e for e in bm.edges if len(e.link_faces)==2 and isloc(e.verts[0])]:
        if not e.is_valid or len(e.link_faces)!=2: continue
        f1,f2=e.link_faces
        if len(f1.verts)!=3 or len(f2.verts)!=3: continue
        q0=min(q(f1),q(f2))
        if q0>=0.1 or f1.normal.dot(f2.normal)<0.999: continue
        a,b=e.verts; c=[v for v in f1.verts if v not in (a,b)][0]; d=[v for v in f2.verts if v not in (a,b)][0]
        if c==d or bm.edges.get((c,d)): continue
        if min(tq(c.co,d.co,a.co),tq(d.co,c.co,b.co))<=q0*1.5: continue
        n0=(f1.normal*f1.calc_area()+f2.normal*f2.calc_area()).normalized()
        ne=bmesh.utils.edge_rotate(e,True)
        if ne is None: continue
        ok=True
        for f in ne.link_faces:
            f.normal_update()
            if f.normal.dot(n0)<0.99: ok=False
        if not ok:
            r=bmesh.utils.edge_rotate(ne,True)
            for f in (r.link_faces if r else []): f.normal_update()
            continue
        n+=1
    return n
for it in range(4): print('flips',flips())
stats('after flips')
# degenerates: dissolve only their edges; revert if manifold breaks
bk=bm.copy()
E=list({e for f in bm.faces if all(isloc(v) for v in f.verts) and f.calc_area()<1e-7 for e in f.edges})
bmesh.ops.dissolve_degenerate(bm,dist=0.004,edges=E)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
if sum(1 for e in bm.edges if not e.is_manifold): bm.free(); bm=bk; print('degenerate dissolve reverted')
else: bk.free()
stats('after degenerate')
# crossings: relax neighbourhood, keep only improving steps
best=len(crossings()); print('crossings start',best)
for it in range(16):
    if best==0: break
    cr=crossings()
    seed=set(v for f1,f2 in cr for f in (f1,f2) for v in f.verts); reg=set(seed)
    for _ in range(1+it//4): reg|=set(e.other_vert(v) for v in list(reg) for e in v.link_edges)
    reg={v for v in reg if isloc(v) and not v.is_boundary}
    old={v:v.co.copy() for v in reg}
    for _ in range(2):
        new={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in reg}
        for v,c in new.items(): v.co=v.co*0.6+c*0.4
    n=len(crossings())
    if n<best: best=n; print('iter %d crossings %d (region %d)'%(it,n,len(reg)))
    else:
        for v,c in old.items(): v.co=c
        print('iter %d rejected (%d)'%(it,n))
stats('final')
bm.to_mesh(fit.data); bm.free(); fit.data.update()
