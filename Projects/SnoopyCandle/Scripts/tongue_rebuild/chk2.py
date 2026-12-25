import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ob=bpy.data.objects; t=ob["V5_PlushTongue"]; bm=bmesh.new(); bm.from_mesh(t.data); bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=bm.edges[:]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
nm=sum(not e.is_manifold for e in bm.edges); dg=sum(f.calc_area()<1e-9 for f in bm.faces); T0=BVHTree.FromBMesh(bm); bm.faces.ensure_lookup_table(); si=sum(1 for a,b in T0.overlap(T0) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts))
print("[ cleaned faces",len(bm.faces),"nonman",nm,"degenerate",dg,"self-int",si)
if nm==0 and si==0: bm.to_mesh(t.data); t.data.update(); bpy.ops.wm.save_mainfile(compress=False); print("[ saved")
p=np.array([(t.matrix_world@v.co)[:] for v in bm.verts])
def tree(n):
    o=ob[n]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',co); m.calc_loop_triangles(); f=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',f); assert o.matrix_world.is_identity; return BVHTree.FromPolygons(co.reshape(-1,3).tolist(),f.reshape(-1,3).tolist())
TR=[tree("V5_Head"),tree("V5_Body")]; AX=[Vector((1,.013,.007)).normalized(),Vector((-.011,-1,.017)).normalized(),Vector((.009,.012,1)).normalized()]
def inside(tr,q):
    v=0
    for a in AX:
        o=q.copy(); n=0
        while n<60:
            h=tr.ray_cast(o,a)
            if h[0] is None: break
            n+=1; o=h[0]+a*1e-4
        v+=n&1
    return v>=2
def dep(tr,q):
    d=tr.find_nearest(q)[3]; return d if d>.02 and inside(tr,q) else 0.
s=p[np.random.default_rng(0).choice(len(p),500,replace=False)]
print("[ seated penetration head %.3f body %.3f"%tuple(max(dep(tr,Vector(q)) for q in p[::12]) for tr in TR))
res=[]
for e_ in(-60,-40,-20,0,20):
    for a_ in(-15,0,15):
        e,a=np.radians(e_),np.radians(a_); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
        res.append((e_,a_,[max(max(dep(tr,Vector(q+d*u)) for q in s) for u in(.5,1.5,3,6,10,16)) for tr in TR]))
for r in sorted(res,key=lambda r:max(r[2]))[:5]: print("[ pull-out elev %d side %d: worst head %.2f body %.2f"%(r[0],r[1],*r[2]))
for i,n in((0,"head"),(1,"body")): r=min(res,key=lambda r:r[2][i]); print("[ best vs",n,"alone",r[0],r[1],"%.2f"%r[2][i])
