# Live Blender: restore recut dup mesh from in-memory backup _predeg (undo degclean). NEVER saves.
import bpy
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bk = bpy.data.meshes['_TMP_Head_V5_EarLSealed_predeg']
old = D.data; D.data = bk; bpy.data.meshes.remove(old); bk.name = '_TMP_Head_V5_EarLSealed'
print('restored', len(bk.vertices), len(bk.polygons))
