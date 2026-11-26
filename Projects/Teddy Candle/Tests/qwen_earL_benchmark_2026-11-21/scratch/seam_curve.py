#!/usr/bin/env python3
"""
Trace the 3D ear-base crease curve: the boundary where ear surface meets head surface.

The ear protrudes from the +X side of the head. At each z level, we need to find
the x-y boundary between "head" and "ear" — the point where the surface normal
points most sideways (max x-component) — to trace the crease.

Approach: for each z in the ear band, find the vertex with max x-component of its
face normal in the ear region. That vertex marks the "outer edge" of the ear at
that z. The line connecting these points across z is the seam curve.

We also look for the INNER boundary: the vertex in the ear region where the
normal points most inward (min x-component), which marks where the ear merges
into the head.
"""
import bmesh, bpy, json, math
from mathutils import Vector

STL = r"G:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\inputs\TeddyFull_orig.stl"
OUT = r"G:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\scratch\seam_curve.json"

for o in list(bpy.data.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.wm.stl_import(filepath=STL)
mesh = next(m for m in bpy.data.meshes if m.polygons)
bm = bmesh.new()
bm.from_mesh(mesh)
bm.normal_update()

# For each z level, find:
# 1. The vertex in the ear region with max x (outer edge)
# 2. The vertex in the ear region with max normal.x (most outward-facing)
# 3. The vertex in the ear region with min normal.x (most inward-facing = where ear meets head)
# 4. The head vertex with max x at that z (head silhouette edge)

results = []
for zi in range(75, 101):
    z = zi * 0.01
    verts = [v for v in bm.verts if abs(v.co.z - z) < 0.005]
    if not verts:
        continue

    # Ear region: x > 0.18, y in [-0.10, 0.25]
    ear_verts = [v for v in verts if v.co.x > 0.18 and -0.10 <= v.co.y <= 0.25]
    # Head region: x <= 0.18
    head_verts = [v for v in verts if v.co.x <= 0.18]

    if not ear_verts:
        results.append({"z": z, "ear_n": 0, "head_n": len(head_verts)})
        continue

    # Outer edge: max x in ear
    outer = max(ear_verts, key=lambda v: v.co.x)
    # Most outward normal in ear (max normal.x)
    outn = max(ear_verts, key=lambda v: v.normal.x)
    # Most inward normal in ear (min normal.x) — this is where ear meets head
    inn = min(ear_verts, key=lambda v: v.normal.x)
    # Head silhouette: max x in head
    head_outer = max(head_verts, key=lambda v: v.co.x) if head_verts else None

    results.append({
        "z": z,
        "ear_n": len(ear_verts),
        "head_n": len(head_verts),
        "ear_outer_x": round(outer.co.x, 5),
        "ear_outer_y": round(outer.co.y, 5),
        "ear_outn_x": round(outn.co.x, 5),
        "ear_outn_y": round(outn.co.y, 5),
        "ear_inn_x": round(inn.co.x, 5),
        "ear_inn_y": round(inn.co.y, 5),
        "head_outer_x": round(head_outer.co.x, 5) if head_outer else None,
        "head_outer_y": round(head_outer.co.y, 5) if head_outer else None,
    })

bm.free()
bpy.data.meshes.remove(mesh)

with open(OUT, "w") as f:
    json.dump({"seam_profile": results}, f, indent=2)
print(f"Wrote {OUT} ({len(results)} z-levels)")
