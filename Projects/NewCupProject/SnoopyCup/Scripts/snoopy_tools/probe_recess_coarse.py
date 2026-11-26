import bpy, mathutils, bmesh, math
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl")
o=bpy.context.selected_objects[0]; bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm)
for u in range(-20,21,2):
    th=u/41.91; d=mathutils.Vector((math.sin(th),-math.cos(th),0)); top=None
    z=20.0
    while z<60:
        h=t.ray_cast(mathutils.Vector((0,0,z))+d*80,-d)
        if (not h[0]) or (80-h[3])<41.9: top=z
        z+=0.1
    print(u, round(top,1) if top else None)
