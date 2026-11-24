import bpy,bmesh,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
x=bpy.data.objects['PlushDog'];backup=bpy.data.objects['head_PRE_SEAT_SMOOTH_BACKUP']
def tree(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 for v in bm.verts:v.co=o.matrix_world@v.co
 bm.normal_update();b=BVHTree.FromBMesh(bm);bm.free();return b
bs=[tree(backup),tree(x)]
for name in ['GlueKey12','GlueKey13']:
 o=bpy.data.objects[name];c=o.matrix_world.translation
 for t in [0,.25,.5,.75,1]:
  p=o.matrix_world@Vector((0,-3.5+7*t,0));vals=[]
  for b in bs:
   q,n,_,d=b.find_nearest(p);vals.append(round((p-q).dot(n),4))
  print(name,tuple(round(v,2) for v in p),vals)
