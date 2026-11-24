import bpy, bmesh, math
from mathutils import Vector
ob = bpy.data.objects["Cup_v3"]
bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
ov = []
for f in bm.faces:
    c = f.calc_center_median()
    if c.z < 0.01: continue
    a = math.degrees(math.acos(max(-1, min(1, -f.normal.z))))
    ang = 90 - a  # overhang angle from horizontal-down... compute down-facing tilt
    tilt = math.degrees(math.acos(max(-1,min(1,-f.normal.z))))   # 0 = facing straight down
    if f.normal.z < 0 and tilt < 45 - 0.05:
        r = math.hypot(c.x, c.y); th = math.degrees(math.atan2(c.x, -c.y))
        if abs(c.z - 110) < 9 and abs(abs(th) - 90) < 20: continue  # lugs
        if abs(th) < 12 and abs(c.z - 15.5) < 7 and r < 39.5: continue  # socket
        ov.append((round(c.z,2), round(r,2), round(th,1), round(90 - tilt,1), round(f.calc_area(),4)))
ov.sort()
print("OTHER", len(ov))
for o in ov[:60]: print(" ", o)
