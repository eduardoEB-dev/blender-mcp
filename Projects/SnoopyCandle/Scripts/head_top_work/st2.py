import bpy
print('cur mesh',bpy.data.objects['PlushDog'].data.name, 'rebuild obj' , 'PlushDog_Rebuild' in bpy.data.objects)
bk=bpy.data.filepath.replace('.blend','_pre_head_top.blend')
with bpy.data.libraries.load(bk) as (src,dst): print([m for m in src.meshes if 'lush' in m or 'Dog' in m][:20])
