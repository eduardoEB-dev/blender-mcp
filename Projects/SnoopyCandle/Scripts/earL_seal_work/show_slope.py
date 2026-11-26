# View only: object mode, overlays off, flat Solid view from the user's screenshot angle; diagnostic objects hidden; hat left where user put it.
import bpy
from mathutils import Vector
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']
for o in bpy.data.objects:
    if o.name.startswith('_TMP_EarL_') or o.name.startswith('_TMP_CUT_'): o.hide_set(True)
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            reg = [r for r in a.regions if r.type == 'WINDOW'][0]
            with bpy.context.temp_override(window=w, area=a, region=reg, active_object=D, object=D):
                if D.mode == 'EDIT': bpy.ops.object.mode_set(mode='OBJECT')
            sp = a.spaces.active; sp.shading.type = 'SOLID'; sp.shading.light = 'STUDIO'; sp.overlay.show_overlays = False
            r = sp.region_3d; d = Vector((0.923, -0.06, -0.379)).normalized()
            r.view_location = Vector((422.41, -35.29, 260.49)); r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 20.8; a.tag_redraw(); break
    break
print('mode', D.mode, '| flat faces', not any(p.use_smooth for p in D.data.polygons[:1000]), '| hat GreenCurve loc', tuple(bpy.data.objects['_TMP_Hat_GreenCurve'].location))
