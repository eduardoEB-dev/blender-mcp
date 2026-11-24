import bpy
for name in ['_TMP_HatFS3','_TMP_Hat_GreenCurve']:
 o=bpy.data.objects[name]
 m=o.data
 print(name,'custom normals',m.has_custom_normals,'attrs',[(a.name,a.domain,a.data_type) for a in m.attributes])
 print('viewport shading',bpy.context.area if bpy.context.area else 'socket')
