"""Finer profile: ear-base crease location + cross-section geometry.
Outputs detailed JSON with per-z x/y extents and the 'ear-only' x range
(verts beyond the head shell x boundary).
"""
import json, os, math
import bpy, bmesh, mathutils
from mathutils import Vector

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(BASE, "inputs", "TeddyFull_orig.stl")
OUT = os.path.join(BASE, "scratch", "profile_ear2.json")

bpy.ops.wm.stl_import(filepath=src)
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
obj = mesh_objs[-1]
me = obj.data
bm = bmesh.new(); bm.from_mesh(me)

# Gather verts in the ear band: z in [0.78, 1.00], x in [0.18, 0.40], y in [-0.05, 0.25]
ear_band = [v.co for v in bm.verts
            if 0.78 <= v.co.z <= 1.00
            and 0.18 <= v.co.x <= 0.40
            and -0.05 <= v.co.y <= 0.25]

print(f"ear band verts: {len(ear_band)}")

# For each z level, find min/max x and min/max y
# Also find the 'head surface' x at that z (verts with x<0.18)
def profile(z, tol=0.003):
    ear_pts = [v.co for v in bm.verts
               if abs(v.co.z - z) < tol
               and v.co.x > 0.18
               and -0.05 < v.co.y < 0.25]
    head_pts = [v.co for v in bm.verts
                if abs(v.co.z - z) < tol
                and v.co.x < 0.18
                and -0.30 < v.co.y < 0.35]
    result = {"z": round(z, 4)}
    if ear_pts:
        xs = [p.x for p in ear_pts]; ys = [p.y for p in ear_pts]
        result["ear_n"] = len(ear_pts)
        result["ear_x"] = [round(min(xs), 5), round(max(xs), 5)]
        result["ear_y"] = [round(min(ys), 5), round(max(ys), 5)]
    if head_pts:
        hx = [p.x for p in head_pts]; hy = [p.y for p in head_pts]
        result["head_n"] = len(head_pts)
        result["head_x"] = [round(min(hx), 5), round(max(hx), 5)]
        result["head_y"] = [round(min(hy), 5), round(max(hy), 5)]
        # head surface x (outermost head shell x at this z, +X side)
        result["head_max_x"] = round(max(hx), 5)
    return result

z_levels = [round(0.78 + i * 0.01, 2) for i in range(23)]  # 0.78 to 1.00
profiles = [profile(z) for z in z_levels]

# Find where ear departs from head: at which z does ear_max_x exceed head_max_x by > 0.005?
crease_z = None
for p in profiles:
    if "ear_max_x" not in p:
        continue
    # ear_x[1] is max x of ear
    if "head_max_x" in p:
        gap = p["ear_x"][1] - p["head_max_x"]
        p["gap"] = round(gap, 5)
        if gap > 0.005 and crease_z is None:
            crease_z = p["z"]

# Find where ear starts (first z where ear_n > 0)
ear_start_z = None
ear_end_z = None
for p in profiles:
    if p.get("ear_n", 0) > 5:  # at least 5 verts
        if ear_start_z is None:
            ear_start_z = p["z"]
        ear_end_z = p["z"]

# max width
max_width_z = max(profiles, key=lambda p: p.get("ear_x", [0,0])[1] - p.get("ear_x", [0,0])[0])

result = {
    "profiles": profiles,
    "ear_start_z": ear_start_z,
    "ear_end_z": ear_end_z,
    "crease_z_first": crease_z,
    "max_width_z": max_width_z.get("z") if max_width_z else None,
    "ear_band_verts": len(ear_band),
}

bm.free()
with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
print("wrote", OUT)
