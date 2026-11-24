import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle')
def bv(o):
 o.data.calc_loop_triangles();return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
O=bv(bpy.data.objects['PlushHat']);H=bv(bpy.data.objects['_PJ_repaired_hat']);B=bv(bpy.data.objects['_PJ_visible_brim']);C=bv(bpy.data.objects['_PJ_fitting_pocket'])
for name in ['_PJ_original','_PJ_visible_brim','_PJ_internal_core','_PJ_fitting_pocket','_PJ_repaired_hat']:
 ob=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(ob.data);print(name,len(bm.verts),len(bm.faces),'bad',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume());bm.free()
for file in ['brim_protected_left.json','brim_protected_right.json']:
 P=[Vector(p) for p in json.loads((root/'Scripts'/file).read_text())]
 print(file)
 for p in P:
  ds=[T.find_nearest(p)[3] for T in [O,H,B,C]]
  if ds[0]<.003 and ds[1]>.003:print('changed',list(p),'original/hat/brim/pocket d',ds)
