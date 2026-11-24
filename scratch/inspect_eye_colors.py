import bpy,json
print('FILE',bpy.data.filepath)
for name in ['EyeL_dome','EyeR_dome','EyeL_black','EyeR_black']:
 o=bpy.data.objects.get(name)
 if o:print(name,'color',tuple(o.color),'slots',[(m.name,tuple(m.diffuse_color)) for m in o.data.materials if m],'matrix',list(o.matrix_world.translation),'hidden',o.hide_get())
