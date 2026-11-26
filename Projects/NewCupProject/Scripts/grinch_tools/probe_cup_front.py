import bpy, mathutils, bmesh, math
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl")
o=bpy.context.selected_objects[0]; me=o.data
vs=[v.co for v in me.vertices]
print("faces",len(me.polygons),"min",[round(min(v[i] for v in vs),3) for i in range(3)],"max",[round(max(v[i] for v in vs),3) for i in range(3)])
bm=bmesh.new(); bm.from_mesh(me); t=BVHTree.FromBMesh(bm)
def r(u,z):
    th=u/41.91; d=mathutils.Vector((math.sin(th),-math.cos(th),0)); h=t.ray_cast(mathutils.Vector((0,0,z))+d*80,-d)
    return 80-h[3] if h[0] else None
for ang in (0,90,180,270):
    a=math.radians(ang); d=mathutils.Vector((math.sin(a),-math.cos(a),0))
    print(ang,[ (z, round(80-h[3],2)) for z in (40,60,80,100) for h in [t.ray_cast(mathutils.Vector((0,0,z))+d*80,-d)] if h[0]])
for z in [30,32,34,36,38,40,50,60,70,80,90,100,110,112,113.25,114,115,115.6,116,116.5]:
    print("z",z,[None if (x:=r(u,z)) is None else round(x,3) for u in (-28,-18,-10,-5,0,5,10,18,28)])
