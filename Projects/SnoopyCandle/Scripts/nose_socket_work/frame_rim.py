import bpy
from mathutils import Vector
tgt = Vector((462.6, -76.0, 222.8)); dirv = Vector((0.25, 0.8, -0.45)).normalized()
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; sp.shading.type = 'SOLID'; r3 = sp.region_3d
            if r3: r3.view_location = tgt; r3.view_distance = 60; r3.view_perspective = 'PERSP'; r3.view_rotation = dirv.to_track_quat('-Z', 'Y')
print("visible near nose:", [o.name for o in bpy.data.objects if o.type == 'MESH' and o.visible_get() and ('Head' in o.name or 'Nose' in o.name or 'GlueKey1' in o.name)])
