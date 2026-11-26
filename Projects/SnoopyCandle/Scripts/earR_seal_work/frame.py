# Viewport only: hide proposal overlays, add display-only markers at flagged spots, frame sealed EarR preview in Solid. No mesh edits.
import bpy, bmesh
from mathutils import Vector, Matrix
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']; coll = H.users_collection[0]
for o in bpy.data.objects:
    if o.name.startswith('_TMP_DIAG_EarR'): o.hide_set(True)
for o in [o for o in bpy.data.objects if o.name.startswith('_TMP_DIAG_EarRMark')]:
    m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
spots = {'TopBack_fold49deg': ((517.6, 19.3, 258.2), (1, 0.1, 0.1, 1)), 'TopFront_12deg': ((517.5, -20.5, 254.5), (1, 0.5, 0, 1)),
         'Lower_boundary_arm_12deg': ((521.2, 8.5, 177.3), (1, 0.85, 0, 1)), 'Back_outward_2mm': ((524.5, 22.0, 243.5), (0.2, 0.4, 1, 1))}
for nm, (p, col) in spots.items():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.6, matrix=Matrix.Translation(Vector(p)))
    me = bpy.data.meshes.new('_TMP_DIAG_EarRMark_' + nm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('_TMP_DIAG_EarRMark_' + nm, me); coll.objects.link(o); o.color = col; o.show_in_front = True; o.hide_render = True
P = bpy.data.objects['_TMP_PREVIEW_EarR_Seated']; P.hide_set(False)
bpy.data.objects['_TMP_Head_V5_EarLSealed'].hide_set(True); H.hide_set(False)
d = Vector((-0.85, 0.3, -0.25)).normalized(); up = Vector((0, 0, 1)); right = d.cross(up).normalized(); up2 = right.cross(d)
rot = Matrix((right, up2, -d)).transposed().to_quaternion()
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        s = a.spaces.active; r3 = s.region_3d
        s.shading.type = 'SOLID'; s.shading.color_type = 'OBJECT'; s.overlay.show_overlays = False; s.clip_start = 0.1
        r3.view_perspective = 'PERSP'; r3.view_rotation = rot; r3.view_location = Vector((528, 0, 222)); r3.view_distance = 140; a.tag_redraw()
print('visible:', [o.name for o in bpy.context.view_layer.objects if o.visible_get() and ('EarR' in o.name or 'Head_V5_Ear' in o.name)])
