# Balance check (run inside Blender): estimated print mass per part, overall center of mass,
# tip margins vs base cloud footprint. Mass = PLA * (skin shell + infill * interior).
import bpy, bmesh, math
from mathutils import Vector

RHO = 1.24e-3            # g/mm3 PLA
SKIN = 0.8               # mm solid skin (2 walls / top-bottom)
INFILL = {"BaseCloud": 0.40}   # default 0.15
COUCH_G = 10.0           # controls + sticks + bracket placeholder (at couch)
PARTS = ["BaseCloud", "MidCloud", "TopCloud", "Couch_Red", "Brim_White", "Ring5_Red", "Ring4_White",
         "Ring3_Red", "Ring2_White", "Ring1_TopCap_Red"]

tot, mom = 0.0, Vector()
for n in PARTS:
    o = bpy.data.objects[n]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    V, C, A = 0.0, Vector(), 0.0
    for f in bm.faces:
        a, b, c = [v.co for v in f.verts]
        v = a.dot(b.cross(c)) / 6; V += v; C += v * (a + b + c) / 4; A += f.calc_area()
    C /= V; bm.free()
    shell = min(V, A * SKIN)
    m = RHO * (shell + INFILL.get(n, 0.15) * (V - shell))
    tot += m; mom += m * C
    print(f"{n:18s} V {V/1000:6.1f} cm3  mass {m:6.1f} g  com ({C.x:6.1f},{C.y:6.1f},{C.z:6.1f})")
cc = Vector((0, 0, 30)); tot += COUCH_G; mom += COUCH_G * cc
print(f"{'Controls+sticks':18s} mass {COUCH_G:6.1f} g  com (0, 0, 30)  (est)")
com = mom / tot
print(f"TOTAL {tot:.0f} g   COM ({com.x:.1f}, {com.y:.1f}, {com.z:.1f})")

# footprint = convex hull of base cloud verts on the bed
pts = sorted({(round(v.co.x, 2), round(v.co.y, 2)) for v in bpy.data.objects["BaseCloud"].data.vertices
              if v.co.z < 0.3})
cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
lo, up = [], []
for p in pts:
    while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
    lo.append(p)
for p in reversed(pts):
    while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
    up.append(p)
hull = lo[:-1] + up[:-1]
print("footprint x", round(min(p[0] for p in hull), 1), round(max(p[0] for p in hull), 1),
      " y", round(min(p[1] for p in hull), 1), round(max(p[1] for p in hull), 1))

def margin(dx, dy):
    best = None
    for i in range(len(hull)):
        a, b = hull[i], hull[(i + 1) % len(hull)]
        ex, ey = b[0] - a[0], b[1] - a[1]; den = dx * ey - dy * ex
        if abs(den) < 1e-9: continue
        t = ((a[0] - com.x) * ey - (a[1] - com.y) * ex) / den
        s = ((a[0] - com.x) * dy - (a[1] - com.y) * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6: best = t if best is None else min(best, t)
    return best

for name, d in {"front -Y": (0, -1), "back +Y": (0, 1), "left -X": (-1, 0), "right +X": (1, 0)}.items():
    m = margin(*d)
    print(f"  {name:9s} margin {m:5.1f} mm  tips at {math.degrees(math.atan(m / com.z)):4.1f} deg")
