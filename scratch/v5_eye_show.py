import bpy
d=bpy.data.objects
if bpy.context.mode=='EDIT_MESH':
 bpy.ops.object.mode_set(mode='OBJECT')
for n in ['_TMP_Head_BackSeat_Curved','V5_EyeL_black','V5_EyeR_black']:
 o=d[n];o.select_set(False);o.hide_set(True)
for n in ['_TMP_Head_V5SmoothEyes','_TMP_V5_EyeL_SmoothJoin','_TMP_V5_EyeR_SmoothJoin']:
 o=d[n];o.hide_set(False)
o=d['_TMP_V5_EyeL_SmoothJoin'];o.select_set(True);bpy.context.view_layer.objects.active=o
print([n for n in ['_TMP_Head_V5SmoothEyes','_TMP_V5_EyeL_SmoothJoin','_TMP_V5_EyeR_SmoothJoin'] if d[n].visible_get()])
