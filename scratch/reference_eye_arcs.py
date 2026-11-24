import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
x=bpy.data.objects['PlushDog'];r=bpy.data.objects['PlushDog_Original']
bm=bmesh.new();bm.from_mesh(r.data)
for v in bm.verts:v.co=r.matrix_world@v.co-Vector((220,0,0))
bvh=BVHTree.FromBMesh(bm)
# Original surface near top eye arcs: nearest head sample relative to current fitted eye surfaces.
for name in ['EyeL_dome','EyeR_dome']:
 o=bpy.data.objects[name];M=x.matrix_world
 top=[M@v.co for v in o.data.vertices if (M@v.co).z>255]
 ds=[(bvh.find_nearest(p)[0]-p).length for p in top]
 print(name,'original top samples',len(top),'nearest dist min/max',min(ds),max(ds))
bm.free()
