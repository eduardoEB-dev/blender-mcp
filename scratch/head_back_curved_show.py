import bpy
p=bpy.data.objects['_TMP_Head_BackSeat_Curved']
if bpy.context.mode=='EDIT_MESH':
 bpy.ops.object.mode_set(mode='OBJECT')
for name in ['V5_PlushDog_Rebuild','_TMP_Head_HatGap','_TMP_Head_HatGap_Level','_TMP_Head_GlueSeat','_TMP_Head_BackSeat']:
 o=bpy.data.objects.get(name)
 if o:
  o.select_set(False)
  o.hide_set(True)
p.hide_set(False)
p.select_set(True)
bpy.context.view_layer.objects.active=p
print(p.name,p.visible_get(),bpy.data.objects['_TMP_Hat_GreenCurve'].visible_get())

