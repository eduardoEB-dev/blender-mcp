import bpy,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'ACTIVE',bpy.context.active_object.name if bpy.context.active_object else None)
for name in ['PlushDog','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','PlushNose']:
 o=bpy.data.objects[name];print(name,len(o.data.vertices),'hidden',o.hide_get(),'viewport_disabled',o.hide_viewport,'location',list(o.matrix_world.translation),'modifiers',[(m.name,m.type) for m in o.modifiers])
