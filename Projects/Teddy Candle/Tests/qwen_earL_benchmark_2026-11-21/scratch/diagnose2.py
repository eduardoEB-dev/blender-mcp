import bpy, bmesh, json
from collections import defaultdict

bpy.ops.wm.read_factory_settings()
bpy.ops.wm.stl_import(filepath='G:/Blender/blender-mcp/Projects/Teddy Candle/Tests/qwen_earL_benchmark_2026-11-21/inputs/TeddyFull_orig.stl')

mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
obj = max(mesh_objs, key=lambda o: len(o.data.vertices))
me = obj.data
bm = bmesh.new()
bm.from_mesh(me)

open_edges = [e for e in bm.edges if e.is_boundary]
nonmanifold = [e for e in bm.edges if len(e.link_faces) > 2]

# Count open/NM edges by z-band
def zband(z):
    if z < 0.1: return '0.0-0.1'
    if z < 0.2: return '0.1-0.2'
    if z < 0.3: return '0.2-0.3'
    if z < 0.4: return '0.3-0.4'
    if z < 0.5: return '0.4-0.5'
    if z < 0.6: return '0.5-0.6'
    if z < 0.7: return '0.6-0.7'
    if z < 0.8: return '0.7-0.8'
    if z < 0.9: return '0.8-0.9'
    return '0.9-1.0'

z_dist_open = defaultdict(int)
z_dist_nm = defaultdict(int)
for e in open_edges:
    mid = (e.verts[0].co + e.verts[1].co) * 0.5
    z_dist_open[zband(mid.z)] += 1
for e in nonmanifold:
    mid = (e.verts[0].co + e.verts[1].co) * 0.5
    z_dist_nm[zband(mid.z)] += 1

# Count open/NM edges in ear region (x > 0.15, z > 0.65)
ear_open = []
ear_nm = []
for e in open_edges:
    mid = (e.verts[0].co + e.verts[1].co) * 0.5
    if mid.x > 0.15 and mid.z > 0.65:
        ear_open.append([round(v,4) for v in mid])
for e in nonmanifold:
    mid = (e.verts[0].co + e.verts[1].co) * 0.5
    if mid.x > 0.15 and mid.z > 0.65:
        ear_nm.append([round(v,4) for v in mid])

# Also: are the open edges forming a continuous loop? Check connectivity
# Group open edges by proximity
import math
def dist(a, b):
    return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2)

# For each open edge, find its endpoints
open_endpoints = set()
for e in open_edges:
    open_endpoints.add(tuple(e.verts[0].co[:]))
    open_endpoints.add(tuple(e.verts[1].co[:]))

result = {
    'total_verts': len(me.vertices),
    'total_faces': len(me.polygons),
    'open_edges': len(open_edges),
    'nonmanifold_edges': len(nonmanifold),
    'z_dist_open': dict(z_dist_open),
    'z_dist_nm': dict(z_dist_nm),
    'ear_region_open_count': len(ear_open),
    'ear_region_open': ear_open,
    'ear_region_nm_count': len(ear_nm),
    'ear_region_nm': ear_nm,
    'open_endpoint_count': len(open_endpoints),
}
with open('G:/Blender/blender-mcp/Projects/Teddy Candle/Tests/qwen_earL_benchmark_2026-11-21/scratch/diag2.json', 'w') as f:
    json.dump(result, f)
print("DONE")
