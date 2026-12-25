import bpy, numpy as np, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; T=bpy.data.objects['PlushTongue']
def bvh_of(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return BVHTree.FromBMesh(bm),bm
bd,bmd=bvh_of(D); bt,bmt=bvh_of(T)
# seam verts: touching both glue (in pocket) and skin faces
def isglue(f):
    loc,n,i,d=bd.find_nearest(f.calc_center_median()); return d<0.05 and n.dot(f.normal)<0
g={f.index:isglue(f) for f in bmt.faces}
seam=set(v.index for v in bmt.verts if len({g[f.index] for f in v.link_faces})==2)
for el in (-20,-30):
    e=math.radians(el); w=Vector((0,-math.cos(e),math.sin(e)))
    bl=[];deep=[]
    for v in bmt.verts:
        h=bd.ray_cast(v.co+w*0.05,w,200)
        if h[0] is not None:
            bl.append(v.index); deep.append(h[3])
    bl=np.array(bl); deep=np.array(deep)
    ins=np.array([i in seam for i in bl])
    nonseam=deep[~ins]
    print(el,'seam verts',len(seam),'blocked',len(bl),'blocked on seam',int(ins.sum()),'blocked off seam',len(nonseam),'their dists',np.round(np.sort(nonseam)[:15],2).tolist(), 'max',round(float(nonseam.max()),2) if len(nonseam) else None)
bmd.free(); bmt.free()
