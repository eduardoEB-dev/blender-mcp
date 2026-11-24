import bpy
print('BRIM MESHES',[(m.name,len(m.vertices),m.users) for m in bpy.data.meshes if any(s in m.name.lower() for s in ['bak','brim','loft'])][:120])
print('HAT ORIGINAL',bpy.data.objects['PlushHat'].name,len(bpy.data.objects['PlushHat'].data.vertices))
