"""Build a solid, manifold uppercase L. Run in Blender's Scripting tab / Text Editor.

WARNING: deletes all existing MESH objects in the current scene before building,
so make sure Letters.blend only has your in-progress L attempt open.
"""

import bpy
import bmesh

# --- parameters (mm, since Blender units are set to meters this is scaled by 0.001) ---
HEIGHT = 140.0   # total height of the L
STROKE = 28.0    # thickness of both the vertical and horizontal strokes
WIDTH = 85.0     # total width (horizontal foot length)
DEPTH = 10.0     # extrusion depth (front-to-back thickness), good for FDM printing
SCALE = 0.001    # mm -> m
NAME = "Letter_L"

# --- clean scene: remove existing mesh objects ---
for obj in list(bpy.data.objects):
    if obj.type == 'MESH':
        bpy.data.objects.remove(obj, do_unlink=True)

# --- build the L outline (CCW in XY plane), 6 verts, single ngon ---
h = HEIGHT * SCALE
w = WIDTH * SCALE
t = STROKE * SCALE
d = DEPTH * SCALE

outline = [
    (0.0, 0.0),
    (w,   0.0),
    (w,   t),
    (t,   t),
    (t,   h),
    (0.0, h),
]

bm = bmesh.new()
verts = [bm.verts.new((x, y, 0.0)) for x, y in outline]
face = bm.faces.new(verts)
bmesh.ops.recalc_face_normals(bm, faces=[face])

# extrude the face along Z to get a solid slab (creates top cap + side walls,
# original face stays as the bottom cap -> fully manifold, no missing faces)
ret = bmesh.ops.extrude_face_region(bm, geom=[face])
extruded_verts = [v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)]
bmesh.ops.translate(bm, vec=(0.0, 0.0, d), verts=extruded_verts)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

mesh = bpy.data.meshes.new(NAME)
bm.to_mesh(mesh)
bm.free()

obj = bpy.data.objects.new(NAME, mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)

print(f"Built {NAME}: {HEIGHT}mm tall, stroke {STROKE}mm, depth {DEPTH}mm")
