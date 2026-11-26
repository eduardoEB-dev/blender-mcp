import bpy, bmesh
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data); bm.clear(); bm.from_mesh(bpy.data.meshes['_TMP_Head_V5_EarLSealed_preslope']); bmesh.update_edit_mesh(D.data)
print('edit mesh restored from _preslope:', len(bm.verts), 'verts; nonmanifold', sum(1 for e in bm.edges if not e.is_manifold))
