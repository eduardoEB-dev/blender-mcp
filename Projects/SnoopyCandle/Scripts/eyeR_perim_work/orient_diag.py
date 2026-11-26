import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
fit=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRFit']; M=fit.matrix_world; C0=Vector((479.07,-53.40,245.14))
def bvh(o):
    Mo=o.matrix_world; return BVHTree.FromPolygons([Mo@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
TG=[bvh(bpy.data.objects[n]) for n in ('_CUT_EyeR_JoinG','_CUT_EyeR_DomeG')]
bm=bmesh.new(); bm.from_mesh(fit.data); bm.normal_update(); R3=M.to_3x3()
rows=[]
for f in bm.faces:
    c=M@f.calc_center_median()
    if (c-C0).length>24: continue
    best=None
    for T in TG:
        h=T.find_nearest(c,0.01)
        if h[0] is not None and (best is None or h[3]<best[3]): best=h
    if best is None: continue
    n=(R3@f.normal).normalized()
    if n.dot(best[1])<=0: continue
    a=f.calc_area(); L=max(e.calc_length() for e in f.edges); q=4*a/(math.sqrt(3)*L*L) if L else 0
    nb=[g for e in f.edges for g in e.link_faces if g!=f]; nd=min(g.normal.dot(f.normal) for g in nb)
    # cutter normal variation near point (crease?)
    cs=[T.find_nearest(c+Vector(o)*0.05,0.1) for T in TG for o in [(1,0,0),(0,1,0),(0,0,1),(-1,0,0),(0,-1,0),(0,0,-1)]]
    cv=min((x[1].dot(best[1]) for x in cs if x[0] is not None),default=1)
    rows.append((tuple(round(x,2) for x in c),round(a,7),round(q,3),round(nd,2),round(n.dot(best[1]),2),round(cv,2)))
import collections
print('n',len(rows)); print('q<0.02:',sum(r[1]<0.02 for r in rows),' min neighbor dot<0 (fold vs neighbors):',sum(r[2]<0 for r in rows),' cutter crease nearby(cv<0.5):',sum(r[4]<0.5 for r in rows))
for r in rows: print(r)
