"""Seat the finished brim in the matching temporary hat for fit preview."""
import bpy, bmesh
from mathutils import Vector
from pathlib import Path

hat = bpy.data.objects['PlushHat']
brim = bpy.data.objects['_SC_Piece']
rest = bpy.data.objects['_SC_Rest']
assert Path(bpy.data.filepath).name == 'SnoopyCandle_V4.blend'
if bpy.context.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
backup = Path(bpy.data.filepath).with_name('SnoopyCandle_V4_prebrim_assembled_preview.blend')
if not backup.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(backup), copy=True)
brim.matrix_world = rest.matrix_world.copy()
hat.hide_set(True)
hat.hide_render = True
for ob in (brim, rest):
    ob.hide_set(False)
    ob.hide_viewport = False
    ob.hide_render = False
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    print(ob.name, 'vertices',len(bm.verts),'nonmanifold edges',sum(not e.is_manifold for e in bm.edges))
    bm.free()
bpy.ops.object.select_all(action='DESELECT')
for ob in (brim, rest):
    ob.select_set(True)
bpy.context.view_layer.objects.active = rest
bpy.context.view_layer.update()
points = [ob.matrix_world @ Vector(p) for ob in (brim, rest) for p in ob.bound_box]
center = (Vector(tuple(min(p[i] for p in points) for i in range(3))) + Vector(tuple(max(p[i] for p in points) for i in range(3)))) / 2
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_location = center
            area.spaces.active.region_3d.view_distance = 185
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Brim seated in temporary hat; original PlushHat hidden. Saved assembled preview.')
