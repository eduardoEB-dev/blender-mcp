import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
v=next(a.spaces.active.region_3d for a in bpy.context.screen.areas if a.type=='VIEW_3D')
q=v.view_rotation
cam=Vector((420,-38,261.4))+q@Vector((0,0,75))
vec=q@Vector((0,0,-1))
dg=bpy.context.evaluated_depsgraph_get()
trees={n:BVHTree.FromObject(bpy.data.objects[n],dg) for n in ['_TMP_Hat_GreenCurve','_TMP_Head_HatGap']}
for px,py in [(50,460),(100,450),(200,445),(300,432),(400,411),(530,395),(530,430),(210,470),(325,465),(490,450)]:
 a=cam+q@Vector(((px-600)/1200*17,(390-py)/1200*17,0))
 h=[]
 for n,t in trees.items():
  p,_,_,d=t.ray_cast(a,vec,120)
  if p: h.append((d,n,tuple(round(c,3) for c in p)))
 print(px,py,sorted(h))
