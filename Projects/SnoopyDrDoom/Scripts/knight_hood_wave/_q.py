import bpy
sc=bpy.context.scene
print([(o.name,o.hide_render) for o in sc.objects][:80], len(sc.objects), [o.name for o in bpy.data.objects if o.name.startswith('TMP_H4') or o.name.startswith('TMPCAM')], sc.camera and sc.camera.name)
