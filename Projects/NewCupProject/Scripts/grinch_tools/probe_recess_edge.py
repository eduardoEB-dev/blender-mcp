import bpy, mathutils, bmesh, math, json
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl")
o=bpy.context.selected_objects[0]; bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm)
res=[]
for i in range(-80,81):
    u=i*0.25; th=u/41.91; d=mathutils.Vector((math.sin(th),-math.cos(th),0)); top=None
    z=25.0
    while z<45:
        h=t.ray_cast(mathutils.Vector((0,0,z))+d*80,-d)
        if (not h[0]) or (80-h[3])<41.85: top=z
        z+=0.05
    res.append((u,top))
json.dump(res,open(r"G:/Blender/blender-mcp/Projects/NewCupProject/GrinchCup/work/cup_recess_edge.json","w"))
