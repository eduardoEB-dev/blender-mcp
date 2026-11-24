import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bv(o):
 o.data.calc_loop_triangles();return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
source=bv(bpy.data.objects['PlushHat']);front=Vector((33.8,-85.9,0)).normalized()
for name in ['_PJ_visible_brim','_PJ_internal_core']:
 for distance in [3,10,15]:
  ob=bpy.data.objects.new('_PJ_interference',bpy.data.objects[name].data.copy());bpy.context.scene.collection.objects.link(ob);ob.location=front*distance
  m=ob.modifiers.new('interference','BOOLEAN');m.object=bpy.data.objects['_PJ_repaired_hat'];m.operation='INTERSECT';m.solver='MANIFOLD'
  bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  bm=bmesh.new();bm.from_mesh(me);bm.transform(ob.matrix_world)
  if bm.verts:
   vs=[v.co.copy() for v in bm.verts]
   print(name,'distance',distance,'vol',bm.calc_volume(),'bounds',[(round(min(v[i] for v in vs),3),round(max(v[i] for v in vs),3)) for i in range(3)],'min source skin distance',min(source.find_nearest(v)[3] for v in vs))
  else:print(name,distance,'NO COLLISION')
  bm.free();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
