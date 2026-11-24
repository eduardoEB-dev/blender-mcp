import bpy,json
for name in ['PlushDog','EyeL_dome','EyeR_dome','EyeL_black','EyeR_black','PlushNose','GlueKey12','GlueKey13']:
 o=bpy.data.objects[name];print(name,'matrix',[list(r) for r in o.matrix_world],'parent',o.parent.name if o.parent else None,'hidden',o.hide_get())
