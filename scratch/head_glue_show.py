import bpy
before=bpy.data.objects['_TMP_Head_HatGap_Level']
after=bpy.data.objects['_TMP_Head_GlueSeat']
if bpy.context.object==before and bpy.context.mode=='EDIT_MESH':
    bpy.ops.object.mode_set(mode='OBJECT')
before.select_set(False)
before.hide_set(True)
after.hide_set(False)
after.select_set(True)
bpy.context.view_layer.objects.active=after
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.tag_redraw()
print(after.name,after.visible_get(),bpy.data.objects['_TMP_Hat_GreenCurve'].visible_get())

