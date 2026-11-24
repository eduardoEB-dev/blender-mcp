import bpy, bmesh, math, mathutils
from mathutils.bvhtree import BVHTree
D=r"d:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/"
def load(p):
    bpy.ops.wm.stl_import(filepath=p); o=bpy.context.selected_objects[0]
    vs=[v.co for v in o.data.vertices]
    mn=[min(v[i] for v in vs) for i in range(3)]; mx=[max(v[i] for v in vs) for i in range(3)]
    bm=bmesh.new(); bm.from_mesh(o.data); print(p.split('/')[-1],"faces",len(o.data.polygons),[round(x,3) for x in mn],[round(x,3) for x in mx])
    return BVHTree.FromBMesh(bm), mn, mx
bpy.ops.wm.read_factory_settings(use_empty=True)
cap=load(D+"cap.stl"); ct=load(D+"test/cap_test_ring.stl")
def prof(t,z):
    out=[]
    for ang in (0,90,180,270):
        a=math.radians(ang); d=mathutils.Vector((math.sin(a),-math.cos(a),0)); o=mathutils.Vector((0,0,z)); p=o; r=[]
        while True:
            h=t.ray_cast(p+d*1e-4,d,100)
            if not h[0]: break
            r.append(round((h[0]-o).length,2)); p=h[0]
        out.append(r)
    return out
# both printed top-down; align by matching z from the bed: sample radial profile vs height
for name,(t,mn,mx) in (("cap",cap),):
    print(name)
    z=mn[2]+0.1
    while z<min(mx[2],mn[2]+24):
        print(f"  h {z-mn[2]:.1f}", prof(t,z)[0], prof(t,z)[1]); z+=0.5
