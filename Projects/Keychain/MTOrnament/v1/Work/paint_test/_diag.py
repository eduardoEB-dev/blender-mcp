import sys, re
sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize")
import tmf_common as tc
import numpy as np

z, zs = tc.load("MTOrnament_paint_seed.3mf")
main = z.read("3D/3dmodel.model").decode("utf-8")

# regex used by world_parts / painted_parts
m = re.search(r'<object id="1"[^>]*>\s*<components>(.*?)</components>', main, re.S)
print("components regex match:", bool(m))
if m:
    print("components inner:", m.group(1)[:300])

# the object opening tag
om = re.search(r'<object id="1"[^>]*>', main)
print("object tag:", om.group(0) if om else None)

# build block
bm = re.search(r"<build>(.*?)</build>", main, re.S)
print("build block:", bm.group(1)[:300] if bm else None)

# items from build
items = tc.build_items(zs) if hasattr(tc, "build_items") else None
print("build_items:", items)

# world_parts
wp = tc.world_parts(z)
print("world_parts keys:", list(wp.keys()))
for oid, parts in wp.items():
    print("oid", oid, "nparts", len(parts))
    for p in parts[:3]:
        v = np.asarray(p[1], dtype=np.float64).flatten()
        print("   v0=%.3f v1=%.3f v2=%.3f" % (v[0], v[1], v[2]))
    V = np.vstack([np.asarray(p[1], dtype=np.float64).flatten() for p in parts])
    print("   xmin=%.3f xmax=%.3f ymin=%.3f ymax=%.3f" % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max()))

# painted_parts (what check_3mf uses)
try:
    pp = tc.painted_parts(z)
    print("painted_parts keys:", list(pp.keys()))
    for oid, parts in pp.items():
        V = np.vstack([np.asarray(p[1], dtype=np.float64).flatten() for p in parts])
        print("   oid", oid, "xmin=%.3f xmax=%.3f ymin=%.3f ymax=%.3f" % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max()))
except Exception as e:
    print("painted_parts err:", e)
