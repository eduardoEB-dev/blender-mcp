import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
hat=bpy.data.objects['_SC_Rest'];o=bpy.data.objects['_HatForwardRecessWork'];bv=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
base=Vector((*hat['candle_mount_center'],hat['candle_seat_z']));f=Vector((33.8,-85.9,0)).normalized()
for sh in [0,5,6,7,8,9,10]:
 thickness=[];missing=0
 for r in [0,10,20,30,40,50,52.9]:
  for i in range(96 if r else 1):
   a=(i+.37)*math.tau/96;p=base+f*sh+Vector((r*math.cos(a),r*math.sin(a),-.02))
   hit,n,idx,d=bv.ray_cast(p,Vector((0,0,-1)),100)
   if hit: thickness.append(d+.02)
   else: missing+=1
 print('shift',sh,'min floor',round(min(thickness),4),'missing',missing)
