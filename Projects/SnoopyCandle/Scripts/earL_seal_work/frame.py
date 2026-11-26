# Viewport only: frame sealed EarL patch in Solid view (flat-shaded dup). No data changes.
import bpy
from mathutils import Vector
tgt = Vector((404, -24, 224)); out = (tgt - Vector((430, -40, 210))).normalized()
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type != 'VIEW_3D': continue
        sp = a.spaces.active; r = sp.region_3d; sp.shading.type = 'SOLID'
        if r.view_perspective == 'CAMERA': r.view_perspective = 'PERSP'
        r.view_location = tgt; r.view_rotation = out.to_track_quat('Z', 'Y'); r.view_distance = 130 * sp.lens / 50; a.tag_redraw()
        print('framed; view from', tuple(round(x, 3) for x in out)); break
    break
