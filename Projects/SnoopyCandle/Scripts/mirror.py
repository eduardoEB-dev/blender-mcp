# Remix step 4: right side (-X, hand-cleaned + patched) mirrored to +X. Bisect at x 0 -> mirror copy -> weld seam
# -> voxel remesh (fuses seam, fixes leftover non-manifold edges). Rest of figure was symmetric within 0.5 (measured).
import bmesh, os
from mathutils import Matrix
MAIN = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle.blend"
assert os.path.normcase(bpy.data.filepath) == os.path.normcase(MAIN), bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=MAIN.replace(".blend", "_halfR.blend"), copy=True)   # backup before mirror
VOXEL = 0.4

o = bpy.data.objects["Remix"]
bm = bmesh.new(); bm.from_mesh(o.data)
geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)   # drop +X
for v in bm.verts:                                                  # snap seam exactly onto x 0
    if abs(v.co.x) < 1e-4: v.co.x = 0.0
half = bm.copy()
for v in half.verts: v.co.x = -v.co.x
bmesh.ops.reverse_faces(half, faces=half.faces)
me = bpy.data.meshes.new("tmp"); half.to_mesh(me); half.free()
bm.from_mesh(me); bpy.data.meshes.remove(me)
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.x == 0.0], dist=1e-4)   # weld seam
bm.to_mesh(o.data); bm.free()
m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = VOXEL
bpy.context.view_layer.objects.active = o
bpy.ops.object.modifier_apply(modifier=m.name)

bm = bmesh.new(); bm.from_mesh(o.data)
P = [v.co for v in o.data.vertices]
print("Remix bbox", [round(min(p[i] for p in P), 1) for i in range(3)], [round(max(p[i] for p in P), 1) for i in range(3)],
      "faces", len(bm.faces), "boundary", sum(1 for e in bm.edges if e.is_boundary),
      "non-manifold", sum(1 for e in bm.edges if not e.is_manifold), "vol", round(bm.calc_volume(signed=True)))
bm.free()
