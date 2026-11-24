import bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
hat=D['_SC_Rest_Rebuild']; ref=D['_SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL']; head=D['V5_PlushDog']
out=[]
out.append(f"hat mw rot/scale same as ref: {np.allclose(np.array(hat.matrix_world)[:3,:3], np.array(ref.matrix_world)[:3,:3])}")
SH=Matrix.Translation((220,0,0))
Mh = SH @ ref.matrix_world   # seated pose, shifted to V5
def verts(o,M):
    n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    M=np.array(M); return a@M[:3,:3].T+M[:3,3]
def bvh(o,M):
    v=verts(o,M); f=[tuple(p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons([tuple(x) for x in v],f), v
hb,hv=bvh(hat,Mh)
db,dv=bvh(head,head.matrix_world)
out.append(f"hat z {hv[:,2].min():.3f}..{hv[:,2].max():.3f}  head z max {dv[:,2].max():.3f}")
C=np.array([234.3+220,2.69])
def inside(tree,pts):
    res=[]
    for p in pts:
        loc,n,i,d=tree.find_nearest(Vector(p))
        if loc is None: res.append(0); continue
        s=(Vector(p)-loc).dot(n)
        res.append(d if s<0 else 0)
    return np.array(res)
# head verts near hat
sel=dv[dv[:,2]>hv[:,2].min()-0.5]
dep=inside(hb,sel)
m=dep>0.01
out.append(f"head verts above hat min z: {len(sel)}, inside hat: {m.sum()}, max depth {dep.max():.2f}")
def bins(P,dep,label):
    th=np.degrees(np.arctan2(P[:,1]-C[1],P[:,0]-C[0]))
    out.append(label+" by theta (deg, front axis -50.5): n, max depth, z range")
    for a in range(-180,180,30):
        k=(th>=a)&(th<a+30)&(dep>0.01)
        if k.any(): out.append(f"  {a:5d}..{a+30:4d}: n={k.sum():6d} max={dep[k].max():6.2f} z {P[k,2].min():.1f}..{P[k,2].max():.1f}")
bins(sel,dep,"HEAD inside HAT")
# hat verts inside head
selh=hv[hv[:,2]<dv[:,2].max()+0.5]
deph=inside(db,selh)
out.append(f"hat verts below head top: {len(selh)}, inside head: {(deph>0.01).sum()}, max depth {deph.max():.2f}")
bins(selh,deph,"HAT inside HEAD")
# ears
for en in ('V5_PlushEarL','V5_PlushEarR'):
    e=D[en]; ev=verts(e,e.matrix_world); se=ev[ev[:,2]>hv[:,2].min()-0.5]
    d=inside(hb,se) if len(se) else np.zeros(1)
    out.append(f"{en}: verts above hat min {len(se)}, inside hat {(d>0.01).sum()}, max {d.max():.2f}, top z {ev[:,2].max():.2f}")
# head top height inside hat footprint vs hat bottom plane
pl=hv[:,2].min()
top=dv[dv[:,2]>pl]
out.append(f"head verts above hat bottom plane z{pl:.3f}: {len(top)}, highest {top[:,2].max()-pl:.2f} mm above plane")
result="\n".join(out); print(result)
