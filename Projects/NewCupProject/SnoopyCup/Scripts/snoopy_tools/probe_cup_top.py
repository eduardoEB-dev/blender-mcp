import bpy, mathutils, bmesh
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl")
o=bpy.context.selected_objects[0]; bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm)
z=108.0
while z<=117:
    h=t.ray_cast(mathutils.Vector((0,-80,z)),mathutils.Vector((0,1,0)))
    print(f"{z:.2f}", f"r={-h[0].y:.3f} n={tuple(round(c,2) for c in h[1])}" if h[0] else "-")
    z+=0.2
