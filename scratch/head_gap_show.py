import bpy
src=bpy.data.objects['V5_PlushDog_Rebuild']
preview=bpy.data.objects['_TMP_Head_HatGap']
if bpy.context.object==src and bpy.context.mode=='EDIT_MESH':
    bpy.ops.object.mode_set(mode='OBJECT')
src.select_set(False)
src.hide_set(True)
preview.hide_set(False)
preview.select_set(True)
bpy.context.view_layer.objects.active=preview
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.tag_redraw()
print('visible head',preview.visible_get(),'visible hat',bpy.data.objects['_TMP_Hat_GreenCurve'].visible_get())
print('file',bpy.data.filepath)
