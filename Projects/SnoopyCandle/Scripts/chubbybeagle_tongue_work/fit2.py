import bpy, numpy as np, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; T=bpy.data.objects['PlushTongue']
def bvh_of(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return BVHTree.FromBMesh(bm),bm
bd,bmd=bvh_of(D); bt,bmt=bvh_of(T)
vs=[v.co.copy() for v in bmt.verts]
out={}
for el in (0,-10,-20,-30,-40):
    a,e=0,math.radians(el); w=Vector((0,-math.cos(e),math.sin(e)))
    ds=[]
    for p in vs:
        h=bd.ray_cast(p+w*0.05,w,200)
        if h[0] is not None: ds.append(h[3])
    ds=np.array(ds)
    # depth of tongue along w (how far to pull before fully clear of pocket)
    proj=np.array([p.dot(w) for p in vs]); depth=proj.max()-proj.min()
    out[el]=dict(blocked=len(ds),lt1=int((ds<1).sum()),lt3=int((ds<3).sum()),lt10=int((ds<10).sum()),min=round(float(ds.min()),2) if len(ds) else None,max_pull=round(float(depth),1))
print(out)
bmd.free(); bmt.free()
