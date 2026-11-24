import bpy
assert bpy.data.filepath.endswith('DoomSnoopy.blend') and len(bpy.data.objects['Original_DogKnight'].data.vertices)==294956
for n in ('TMP_HoodShell_Wave','TMP_HoodShell_Fixed','TMP_HoodWave','TMP_W2'):
    o=bpy.data.objects.get(n)
    if o:
        me=o.data;bpy.data.objects.remove(o)
        if me.users==0:bpy.data.meshes.remove(me)
        print('deleted',n)
bpy.ops.wm.save_mainfile()
print('left TMP:',[o.name for o in bpy.data.objects if o.name.startswith('TMP_Hood')],'saved')
