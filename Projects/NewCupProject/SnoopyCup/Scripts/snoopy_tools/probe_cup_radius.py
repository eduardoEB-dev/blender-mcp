import bpy, mathutils, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"d:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl")
o=bpy.context.selected_objects[0]; me=o.data
print("dims",tuple(o.dimensions), "faces",len(me.polygons))
vs=[v.co for v in me.vertices]
print("min",[min(v[i] for v in vs) for i in range(3)],"max",[max(v[i] for v in vs) for i in range(3)])
from mathutils.bvhtree import BVHTree
import bmesh
bm=bmesh.new(); bm.from_mesh(me); t=BVHTree.FromBMesh(bm)
for ang in (0,-20,20,-40,40):
  row=[]
  for z in range(0,150,5):
    a=math.radians(ang); d=mathutils.Vector((math.sin(a),-math.cos(a),0))
    h=t.ray_cast(mathutils.Vector((0,0,z))+d*80,-d)
    row.append(f"{z}:{(80-h[3]) if h[0] else None:.2f}" if h[0] else f"{z}:-")
  print(ang," ".join(row))
