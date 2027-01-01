import bpy
old=bpy.data.objects['TMP_HoodShell_Wave'];assert old.mode=='OBJECT'
w2=bpy.data.objects['TMP_W2'];assert len(w2.data.vertices)==293899
om=old.data;bpy.data.objects.remove(old);bpy.data.meshes.remove(om)
w2.name='TMP_HoodShell_Wave';w2.data.name='TMP_HoodShell_Wave';w2.hide_set(False)
for p in w2.data.polygons:p.select=False
print(w2.name,len(w2.data.vertices),len(w2.data.polygons))
