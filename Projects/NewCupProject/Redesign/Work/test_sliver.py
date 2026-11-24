import sys; sys.path.insert(0, r"D:/Blender/blender-mcp/Projects/NewCupProject/Redesign/Scripts")
import bpy, bmesh
from mathutils.geometry import normal, area_tri
ob = bpy.data.objects["Cup_v3"]
bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
def ok(m, a, min_dot):
    for f in m.link_faces:
        if a in f.verts: continue
        co = [a.co if v == m else v.co for v in f.verts]
        if area_tri(*co) < 1e-4 or normal(co).dot(f.normal) < min_dot: return False
    return True
for md in (0.95, 0.5):
    bad = [f for f in bm.faces if f.calc_area() < 1e-4]
    res = []
    for f in bad:
        e = min(f.edges, key=lambda e: e.calc_length()); a, b = e.verts
        res.append((round(e.calc_length(),3), ok(a,b,md), ok(b,a,md)))
    print("TEST", md, len(bad), res)
