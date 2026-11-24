import bpy,json
print('head props',dict(bpy.data.objects['PlushDog'].items()))
print('head backups',[(o.name,len(o.data.vertices)) for o in bpy.data.objects if o.type=='MESH' and ('head' in o.name.lower() or o.name.startswith('PlushDog'))])
print('eye props',dict(bpy.data.objects['EyeL_black'].items()))
