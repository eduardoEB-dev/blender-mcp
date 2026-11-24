import bpy
o=bpy.data.objects['PlushDog']; r=bpy.data.objects['PlushDog_Rebuild']
print('PlushDog verts',len(o.data.vertices),'mesh',o.data.name,'users',o.data.users)
print('Rebuild verts',len(r.data.vertices),'mesh',r.data.name)
print('dirty',bpy.data.is_dirty)
for n in ('_pre_head_top','_pre_head_rebuild'):
    bk=bpy.data.filepath.replace('.blend',n+'.blend')
    with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
    ob=dst.objects[0]; print(n,'mesh',ob.data.name,len(ob.data.vertices))
    me=ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
