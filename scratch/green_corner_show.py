import bpy
candidate=bpy.data.objects['_TMP_Hat_GreenCurve']
previous=bpy.data.objects['_TMP_HatFS3_fix']
previous.select_set(False)
previous.hide_set(True)
candidate.hide_set(False)
candidate.select_set(True)
bpy.context.view_layer.objects.active=candidate
for screen in [bpy.context.screen]:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active.region_3d
            view.view_rotation=(.5,.5,-.5,-.5)
            view.view_perspective='ORTHO'
            area.tag_redraw()
print('Preview visible:',candidate.visible_get(),'active:',bpy.context.view_layer.objects.active.name)
print('Restorable comparison:',bpy.data.objects['_TMP_HatFS3'].hide_get(),previous.hide_get())
