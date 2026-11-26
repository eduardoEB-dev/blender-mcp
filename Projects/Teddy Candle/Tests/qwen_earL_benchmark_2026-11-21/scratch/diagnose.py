import bpy, bmesh, json
from collections import defaultdict

bpy.ops.wm.read_factory_settings()
bpy.ops.wm.stl_import(filepath='G:/Blender/blender-mcp/Projects/Teddy Candle/Tests/qwen_earL_benchmark_2026-11-21/inputs/TeddyFull_orig.stl')

# find the imported mesh object (largest vertex count = comp0)
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
obj = max(mesh_objs, key=lambda o: len(o.data.vertices))

me = obj.data
bm = bmesh.new()
bm.from_mesh(me)

open_edges = [e for e in bm.edges if e.is_boundary]
nonmanifold = [e for e in bm.edges if len(e.link_faces) > 2]

open_samples = []
for e in open_edges[:50]:
    v0 = e.verts[0].co
    v1 = e.verts[1].co
    mid = (v0 + v1) * 0.5
    open_samples.append([round(v,4) for v in mid])

nm_samples = []
for e in nonmanifold[:50]:
    v0 = e.verts[0].co
    v1 = e.verts[1].co
    mid = (v0 + v1) * 0.5
    nm_samples.append([round(v,4) for v in mid])

z_dist = defaultdict(int)
for e in open_edges:
    v0 = e.verts[0].co
    v1 = e.verts[1].co
    z = (v0.z + v1.z) * 0.5
    z_dist[round(z,1)] += 1

report = {
    'total_verts': len(bm.verts),
    'total_faces': len(bm.faces),
    'open_edges': len(open_edges),
    'nonmanifold_edges': len(nonmanifold),
    'open_samples': open_samples,
    'nm_samples': nm_samples,
    'open_z_dist': dict(z_dist)
}
out = 'G:/Blender/blender-mcp/Projects/Teddy Candle/Tests/qwen_earL_benchmark_2026-11-21/scratch/diag.json'
with open(out, 'w') as f:
    json.dump(report, f)
print('DONE')
bm.free()
