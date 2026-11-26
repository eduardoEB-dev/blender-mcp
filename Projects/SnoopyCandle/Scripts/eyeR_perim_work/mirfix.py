# Local crossing relax on _EyesMirror for crossings NOT preexisting on original surface, EyeL side zone (rL<26, x<P+1). Accept only improving steps. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
o=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirror']; src=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']
TS=BVHTree.FromPolygons([v.co.copy() for v in src.data.vertices],[tuple(p.vertices) for p in src.data.polygons])
bm=bmesh.new(); bm.from_mesh(o.data)
def zone(f): c=f.calc_center_median(); return (c-C0L).length<26.5 and c.x<P+1.5
def onsrc(f): return all(TS.find_nearest(v.co,1e-4)[0] is not None for v in f.verts)
def crossings():
    bm.verts.index_update()
    LF=[f for f in bm.faces if zone(f)]; fl=[[v.index for v in f.verts] for f in LF]
    T=BVHTree.FromPolygons([v.co for v in bm.verts],fl)
    return [(LF[i],LF[j]) for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j])]
allc=crossings(); pre=[p for p in allc if onsrc(p[0]) and onsrc(p[1])]
print('zone crossings %d (preexisting on original surface %d)'%(len(allc),len(pre)))
from mathutils.kdtree import KDTree
def srccross():
    vs=[v.co.copy() for v in src.data.vertices]; F=[tuple(p.vertices) for p in src.data.polygons]
    FL=[f for f in F if (sum((vs[k] for k in f),Vector())/len(f)-C0L).length<32]
    T=BVHTree.FromPolygons(vs,FL); out=[]
    for i,j in T.overlap(T):
        if i<j and not set(FL[i])&set(FL[j]): out.append(sum((vs[k] for k in FL[i]),Vector())/len(FL[i]))
    return out
SC=srccross(); KS=KDTree(len(SC))
for i,p in enumerate(SC): KS.insert(p,i)
KS.balance(); print('source crossings near EyeL',len(SC))
def newc():
    return [p for p in crossings() if KS.find(p[0].calc_center_median())[2]>1.0]
cur=newc(); best=len(cur); print('new crossings start',best)
for it,(R,K) in enumerate([(0,2),(1,2),(2,3),(3,4),(4,6),(6,8),(8,10)]*2):
    if best==0: break
    seed={v for f1,f2 in cur for f in (f1,f2) for v in f.verts}; reg=set(seed)
    for _ in range(R): reg|={e.other_vert(v) for v in list(reg) for e in v.link_edges}
    reg={v for v in reg if not v.is_boundary}
    old={v:v.co.copy() for v in reg}
    for _ in range(K):
        new={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in reg}
        for v,c in new.items():
            z=v.co.z; v.co=v.co*0.5+c*0.5
            if abs(z-265.0)<1e-4: v.co.z=z   # keep flat top flat
    c2=newc()
    if len(c2)<best: best=len(c2); cur=c2; print('step R%d K%d new crossings %d (region %d)'%(R,K,best,len(reg)))
    else:
        for v,c in old.items(): v.co=c
        print('step R%d K%d rejected (%d)'%(R,K,len(c2)))
print('remaining new crossings',best,[tuple(round(x,1) for x in (p[0].calc_center_median())) for p in cur][:20])
bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update()
