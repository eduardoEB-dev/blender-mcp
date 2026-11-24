import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
head=D['V5_PlushDog']; ref=D['_SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL']; hat=D['_SC_Rest_Rebuild']
def verts(o,M):
    n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    M=np.array(M); return a@M[:3,:3].T+M[:3,3]
Mh=Matrix.Translation((220,0,0))@ref.matrix_world
hv=verts(hat,Mh); hb=BVHTree.FromPolygons([tuple(x) for x in hv],[tuple(p.vertices) for p in hat.data.polygons])
dv=verts(head,head.matrix_world)
def parity(t,p):
    c=0; o=Vector(p); d=Vector((0.0001,0.0002,1)).normalized()
    while True:
        loc,n,i,dist=t.ray_cast(o,d)
        if loc is None: break
        c+=1; o=loc+d*1e-4
    return c%2==1
pl=hv[:,2].min(); out=[]
sel=dv[dv[:,2]>pl]
ins=np.array([parity(hb,p) for p in sel]); P=sel[ins]
out.append(f"head verts above plane {len(sel)}, inside hat {ins.sum()}, outside {(~ins).sum()}")
C=np.array([234.3+220,2.69]); 
def rep(P,lab):
    th=np.degrees(np.arctan2(P[:,1]-C[1],P[:,0]-C[0])); out.append(lab)
    for a in range(-180,180,30):
        k=(th>=a)&(th<a+30)
        if k.any(): out.append(f"  {a:5d}..{a+30:4d}: n={k.sum():5d} height above plane max {P[k,2].max()-pl:5.2f} xy {P[k,0].mean():.1f},{P[k,1].mean():.1f}")
rep(P,"inside hat:"); rep(sel[~ins],"above plane but OUTSIDE hat:")
for en in ('V5_PlushEarL','V5_PlushEarR'):
    e=D[en]; ev=verts(e,e.matrix_world); se=ev[ev[:,2]>pl]
    k=np.array([parity(hb,p) for p in se]) if len(se) else np.zeros(0,bool)
    out.append(f"{en}: above plane {len(se)}, inside hat {k.sum()}, max {se[:,2].max()-pl if len(se) else 0:.2f} above")
print("\n".join(out))
