import bpy
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bk = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precurve']
old = D.data; cp = bk.copy(); D.data = cp; cp.name = '_TMP_Head_V5_EarLSealed'
if old.users == 0: bpy.data.meshes.remove(old)
print('reverted to _precurve copy; verts', len(cp.vertices))
