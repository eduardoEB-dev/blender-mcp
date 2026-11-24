import bpy
collection = bpy.data.collections.get('Peanuts Bases - Engraved')
if collection:
    for obj in list(collection.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(collection)
obj = bpy.data.objects.get('Temporary SVG cutter')
if obj:
    bpy.data.objects.remove(obj, do_unlink=True)
for obj in bpy.data.collections['Peanuts Bases - Draft'].objects:
    obj.hide_set(False)
    obj.hide_render = False
