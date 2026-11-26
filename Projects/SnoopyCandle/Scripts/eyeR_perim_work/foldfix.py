# Relax flipped pocket faces on _EyeRFit (faces on grown cutter facing out of pocket). Per-spot accept only if spot flips drop, crossings stay 0, eye clearance not reduced below 0. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
fit=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRFit']; M=fit.matrix_world; Mi=M.inverted(); R3=M.to_3x3(); C0=Vector((479.07,-53.40,245.14))
def bvh(o):
    Mo=o.matrix_world; return BVHTree.FromPolygons([Mo@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
TG=[bvh(bpy.data.objects[n]) for n in ('_CUT_EyeR_JoinG','_CUT_EyeR_DomeG')]
TE=[bvh(bpy.data.objects[n]) for n in ('_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome')]
bm=bmesh.new(); bm.from_mesh(fit.data); bm.normal_update()
def near(T_,c,r):
    best=None
    for T in T_:
        h=T.find_nearest(c,r)
        if h[0] is not None and (best is None or h[3]<best[3]): best=h
    return best
def flipped(f):
    c=M@f.calc_center_median()
    if (c-C0).length>24: return False
    b=near(TG,c,0.01); return b is not None and (R3@f.normal).dot(b[1])>0
def ncross(fs):
    vs=list({v for f in fs for v in f.verts}); ix={v:i for i,v in enumerate(vs)}; fl=[[ix[v] for v in f.verts] for f in fs]
    T=BVHTree.FromPolygons([M@v.co for v in vs],fl); return sum(1 for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j]))
def minclear(vs):
    m=1
    for v in vs:
        p=M@v.co; b=near(TE,p,0.3)
        if b: m=min(m,(p-b[0]).dot(b[1]))
    return m
F=[f for f in bm.faces if flipped(f)]; print('flipped start',len(F))
RR=float(__import__("os").environ.get("RR","0.3")) if False else 0.3
fixed=0; spots=[f.calc_center_median().copy() for f in F]
for cen in spots:
    reg={v for v in bm.verts if (v.co-cen).length<RR}  # head scale 1 -> mm
    if not reg: continue
    ring={g for v in reg for g in v.link_faces}; wide={g for f in ring for v in f.verts for g in v.link_faces}
    reg={v for v in reg if not v.is_boundary}
    f0=sum(flipped(f) for f in wide); c0=ncross(wide); m0=minclear(reg); old={v:v.co.copy() for v in reg}
    ok=False
    for it in range(6):
        new={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in reg}
        for v,c in new.items(): v.co=v.co*0.5+c*0.5
        for f in wide: f.normal_update()
        if sum(flipped(f) for f in wide)==0: ok=True; break
    if ok and ncross(wide)<=c0 and minclear(reg)>=min(m0,0.0): fixed+=1
    else:
        for v,c in old.items(): v.co=c
        for f in wide: f.normal_update()
bm.normal_update(); print('spots fixed',fixed,'flipped now',sum(flipped(f) for f in bm.faces))
bm.to_mesh(fit.data); bm.free(); fit.data.update()
