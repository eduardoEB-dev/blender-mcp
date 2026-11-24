import bpy, bmesh, math, mathutils
from mathutils.bvhtree import BVHTree
D=r"d:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/"
def load(p):
    bpy.ops.wm.stl_import(filepath=p); o=bpy.context.selected_objects[0]
    vs=[v.co for v in o.data.vertices]
    mn=[min(v[i] for v in vs) for i in range(3)]; mx=[max(v[i] for v in vs) for i in range(3)]
    bm=bmesh.new(); bm.from_mesh(o.data); return BVHTree.FromBMesh(bm), mn, mx, len(o.data.polygons)
bpy.ops.wm.read_factory_settings(use_empty=True)
cup=load(D+"cup.stl"); ring=load(D+"test/lid_test_ring.stl")
print("cup", [round(x,3) for x in cup[1]], [round(x,3) for x in cup[2]])
print("ring",[round(x,3) for x in ring[1]], [round(x,3) for x in ring[2]])
def hits(t, z, ang, off):
    a=math.radians(ang); d=mathutils.Vector((math.sin(a),-math.cos(a),0))
    o=mathutils.Vector((off[0],off[1],z+off[2])); res=[]; p=o.copy(); dist=0
    while True:
        h=t.ray_cast(p+d*1e-4, d, 100)
        if not h[0]: break
        r=(h[0]-o).length; res.append(round(r,3)); p=h[0]
    return res
# ring was recentred: its xy centre = bbox centre, z0 = 104.5
ox=-(ring[1][0]+ring[2][0])/2; oy=-(ring[1][1]+ring[2][1])/2
print("ring offset xy", round(ox,3), round(oy,3))
diff=0
for z in [105,106,107,108,109,110,111,112,113,114,115,115.5,116,116.4,116.7]:
    for ang in (0,45,90,135,180,225,270,315):
        a=hits(cup[0],z,ang,(0,0,0)); b=hits(ring[0],z-104.5,ang,(-ox*0,-oy*0,0))
        b2=hits(ring[0],z-104.5,ang,(0,0,0))
        if a!=b2:
            diff+=1
            if diff<40: print(f"z {z} ang {ang}: cup {a}  ring {b2}")
print("mismatches",diff)
