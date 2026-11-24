import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
hat=bpy.data.objects['_SC_Rest']
with bpy.data.libraries.load(str(Path(bpy.data.filepath).with_name('SnoopyCandle_V4_pre_candle_hat.blend')),link=False) as (a,b): b.objects=['_SC_Rest']
source=b.objects[0];vs=[hat.matrix_world@v.co for v in source.data.vertices];bv=BVHTree.FromPolygons(vs,[list(p.vertices) for p in source.data.polygons])
cx,cy=hat['candle_mount_center'];z=hat['candle_seat_z']
forward=Vector((33.8,-85.9,0)).normalized()
for mode,vec in [('brim',forward),('face',Vector((0,-1,0)))]:
 for shift in [0,3,5,6,8,10,12,15]:
  c=Vector((cx,cy,z+12))+vec*shift
  widths=[];miss=0
  for i in range(720):
   a=(i+.37)*math.tau/720;d=Vector((math.cos(a),math.sin(a),0));hit,n,idx,dist=bv.ray_cast(c,d,200)
   if hit: widths.append(dist-53)
   else: miss+=1
  # Crown material above the recess floor that will remain behind the new circle.
  high=[p.z for p in vs if (p.x-c.x)**2+(p.y-c.y)**2>53**2]
  print(mode,'shift',shift,'center',tuple(round(v,2) for v in c[:2]),'rim12 min',round(min(widths),3),'miss',miss,'remaining crown max',round(max(high),3))
print('brim forward',list(forward))
bpy.data.objects.remove(source,do_unlink=True)
