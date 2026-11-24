import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
with bpy.data.libraries.load(str(Path(bpy.data.filepath).with_name('SnoopyCandle_V4_pre_candle_hat.blend')),link=False) as (a,b): b.objects=['_SC_Rest']
o=b.objects[0];bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();print(list(o.location));vs=[o.matrix_world@v.co for v in o.data.vertices];bv=BVHTree.FromPolygons(vs,[list(p.vertices) for p in o.data.polygons])
best=None
for cx in [232,234,236,238]:
 for cy in [4,6,8,10]:
  ds=[]
  for i in range(180):
   hit,n,idx,d=bv.ray_cast(Vector((cx,cy,275)),Vector((math.cos(i*math.tau/180),math.sin(i*math.tau/180),0)),200)
   ds.append(d if hit else 0)
  m=min(ds)
  if best is None or m>best[0]: best=(m,cx,cy)
print('best inscribed radius at z275',best,'scale for 9mm rim',62/best[0])
bpy.data.objects.remove(o,do_unlink=True)
print('plush objects',[o.name for o in bpy.data.objects if any(k in o.name for k in ['Plush','EyeL','EyeR','GlueKey12','GlueKey13'])])

