# Pocket relief on _TMP_..._EyeRFit: contact verts pushed off eye along eye normal to clearance ALLOW, tapered to 0 near contact-zone border (visible lip) over TAPER mm; floor clearance MINC everywhere. NEVER saves.
import bpy, bmesh, numpy as np, math, heapq, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ALLOW=float(os.environ.get('ALLOW','0.04')); TAPER=float(os.environ.get('TAPER','0.4')); MINC=0.004
FIT='_TMP_Head_V5SmoothEyes_EyeRFit'; RC='_TMP_Head_V5SmoothEyes_EyeRRecut'
C0=Vector((479.07,-53.40,245.14))
fit=bpy.data.objects[FIT]; rc=bpy.data.objects[RC]
# restart from approved recut coords each run
co=np.empty(len(rc.data.vertices)*3); rc.data.vertices.foreach_get('co',co); fit.data.vertices.foreach_set('co',co); fit.data.update()
def bvh(o):
    M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
TE=[bvh(bpy.data.objects[n]) for n in ('_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome')]
M=fit.matrix_world; Mi=M.inverted()
bm=bmesh.new(); bm.from_mesh(fit.data); bm.verts.ensure_lookup_table()
info={}
for v in bm.verts:
    p=M@v.co
    if (p-C0).length>26: continue
    best=None
    for T in TE:
        h=T.find_nearest(p,0.3)
        if h[0] is not None and (best is None or h[3]<best[3]): best=h
    if best is None: continue
    d=(p-best[0]).dot(best[1])
    if d<ALLOW: info[v.index]=(d,best[0],best[1])
contact=set(info)
# geodesic dist from contact-zone border
dist={}; pq=[]
for i in contact:
    v=bm.verts[i]
    if any(e.other_vert(v).index not in contact for e in v.link_edges): dist[i]=0.0; pq.append((0.0,i))
heapq.heapify(pq)
while pq:
    dd,i=heapq.heappop(pq)
    if dd>dist.get(i,1e9) or dd>TAPER: continue
    v=bm.verts[i]
    for e in v.link_edges:
        j=e.other_vert(v).index
        if j in contact:
            nd=dd+e.calc_length()
            if nd<dist.get(j,1e9): dist[j]=nd; heapq.heappush(pq,(nd,j))
mv=[]
for i,(d,q,n) in info.items():
    s=min(1.0,dist.get(i,TAPER)/TAPER); s=s*s*(3-2*s)
    nd=max(d,ALLOW*s,MINC)
    if nd>d+1e-7:
        bm.verts[i].co=Mi@(q+n*nd); mv.append(nd-d)
bm.to_mesh(fit.data); bm.free(); fit.data.update()
mv=np.array(mv)
print('ALLOW %.3f TAPER %.2f: contact verts %d, border %d, moved %d, move mean %.4f max %.4f'%(ALLOW,TAPER,len(contact),sum(1 for x in dist.values() if x==0),len(mv),mv.mean(),mv.max()))
