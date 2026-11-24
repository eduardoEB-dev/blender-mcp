import bpy, bmesh, json, math
from mathutils import Vector

SRC = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Archive\2026-11-21_preFillParts\TeddyFull_orig.stl"
OUT = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\scratch\ear_profile.json"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=SRC)
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
obj = mesh_objs[-1]
me = obj.data

bm = bmesh.new(); bm.from_mesh(me)

# find comp1 verts (x>0.28, z in 0.24-0.29)
comp1_vids = set()
for v in bm.verts:
    if v.co.x > 0.28 and 0.23 < v.co.z < 0.30:
        comp1_vids.add(v.index)
print(f"comp1 verts: {len(comp1_vids)}")
comp1_fids = set()
for f in bm.faces:
    if all(v.index in comp1_vids for v in f.verts):
        comp1_fids.add(f.index)
print(f"comp1 faces: {len(comp1_fids)}")

# 2D cross-section: ear axis. Ear is on +X side.
# Ear axis ~ +Y direction (ear pokes out sideways). Cross-section plane: x = constant.
# Sample several x-slices through the ear base region.
# The ear base is where ear meets head. Find ear centroid.
cen = sum((v.co for v in bm.verts if v.index in comp1_vids), Vector()) / max(len(comp1_vids), 1)
print(f"ear centroid: x={cen.x:.4f} y={cen.y:.4f} z={cen.z:.4f}")

# The ear protrudes in +X from head. Head surface near ear base is at some x.
# Let's profile x-range of comp1: min and max x
xs = [v.co.x for v in bm.verts if v.index in comp1_vids]
ys = [v.co.y for v in bm.verts if v.index in comp1_vids]
zs = [v.co.z for v in bm.verts if v.index in comp1_vids]
print(f"x: {min(xs):.4f} .. {max(xs):.4f}")
print(f"y: {min(ys):.4f} .. {max(ys):.4f}")
print(f"z: {min(zs):.4f} .. {max(zs):.4f}")

# Now: cross-section at ear's x-midplane, in the y-z plane.
# This shows the ear's outline as it sits.
xmid = (min(xs) + max(xs)) / 2
print(f"cross-section at x={xmid:.4f}")

# For each z-slice in the ear's z-range, find y-extent
profile = []
zlo, zhi = min(zs), max(zs)
nz = 40
for i in range(nz + 1):
    z = zlo + (zhi - zlo) * i / nz
    # find faces whose z is close to this
    yxs = []
    for v in bm.verts:
        if v.index in comp1_vids and abs(v.co.z - z) < (zhi - zlo) / nz * 0.6:
            yxs.append(v.co)
    if len(yxs) >= 2:
        ymin = min(v.y for v in yxs)
        ymax = max(v.y for v in yxs)
        profile.append({"z": round(z, 5), "ymin": round(ymin, 5), "ymax": round(ymax, 5), "nverts": len(yxs)})
print(f"profile points: {len(profile)}")

# Also: does the ear have a "socket" opening? Check if comp1 is a closed shell or has an open bottom.
# Count open edges of comp1
open_edges = 0
boundary_vids = set()
for e in bm.edges:
    v1, v2 = e.verts
    if v1.index in comp1_vids or v2.index in comp1_vids:
        # check if edge is shared by 2 comp1 faces or 1 (open)
        nf = 0
        for lf in e.link_faces:
            if lf.index in comp1_fids:
                nf += 1
        if nf == 1:
            open_edges += 1
            boundary_vids.add(v1.index); boundary_vids.add(v2.index)
print(f"comp1 open edges: {open_edges}, boundary verts: {len(boundary_vids)}")

# Where is the boundary? If at bottom (low z) → open socket into head
bvids = [v.co for v in bm.verts if v.index in boundary_vids]
if bvids:
    bz = [v.z for v in bvids]
    by = [v.y for v in bvids]
    bx = [v.x for v in bvids]
    print(f"boundary: z={min(bz):.4f}..{max(bz):.4f} y={min(by):.4f}..{max(by):.4f} x={min(bx):.4f}..{max(bx):.4f}")

# Save
result = {
    "centroid": [round(cen.x, 5), round(cen.y, 5), round(cen.z, 5)],
    "x_range": [round(min(xs), 5), round(max(xs), 5)],
    "y_range": [round(min(ys), 5), round(max(ys), 5)],
    "z_range": [round(min(zs), 5), round(max(zs), 5)],
    "profile": profile,
    "open_edges": open_edges,
    "n_boundary_verts": len(boundary_vids),
    "boundary_z_range": [round(min((v.z for v in bvids), default=0), 5), round(max((v.z for v in bvids), default=0), 5)],
    "boundary_y_range": [round(min((v.y for v in bvids), default=0), 5), round(max((v.y for v in bvids), default=0), 5)],
    "n_comp1_verts": len(comp1_vids),
    "n_comp1_faces": len(comp1_fids),
}
with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print("wrote", OUT)
