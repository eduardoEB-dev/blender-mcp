import bpy
for lib in list(bpy.data.libraries):
    users = [i for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images, bpy.data.node_groups) for i in coll if i.library == lib]
    print("library", lib.filepath, "linked IDs", len(users), "users", lib.users)
    if not users: bpy.data.libraries.remove(lib); print("  removed unused library entry")
print("save_version", bpy.context.preferences.filepaths.save_version, "file", bpy.data.filepath, "dirty", bpy.data.is_dirty)
