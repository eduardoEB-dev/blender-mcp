import bpy
from mathutils import Vector
print('FILE',bpy.data.filepath,'MODE',bpy.context.mode)
for o in bpy.context.scene.objects:
    if o.type=='MESH' and ('Hat' in o.name or 'Brim' in o.name or not o.hide_get()):
        print(o.name,len(o.data.vertices),o.hide_get(),o.hide_viewport,tuple(o.location))
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D' and screen.name==bpy.context.screen.name:
            r=a.spaces.active.region_3d
            print('VIEW',r.view_perspective,tuple(r.view_rotation),tuple(r.view_location),r.view_distance)
