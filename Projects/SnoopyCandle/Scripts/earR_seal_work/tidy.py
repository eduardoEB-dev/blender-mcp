import bpy
o = bpy.data.objects.get('_TMP_SEALREF')
if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
for o in bpy.data.objects:
    if o.name.startswith('_TMP_DIAG_EarR'): o.hide_set(True)
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']; H.hide_set(False); bpy.data.objects['_TMP_PREVIEW_EarR_Seated'].hide_set(False)
print('active preview', H.data.name, len(H.data.vertices), '| cutter', bpy.data.objects['_TMP_CUT_EarR_v1'].hide_get(), '| rollback', bpy.data.meshes['_TMP_Head_V5_EarRSealed_preJunction'].use_fake_user)
