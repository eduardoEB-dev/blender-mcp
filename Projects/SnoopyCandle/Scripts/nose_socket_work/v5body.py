import bpy
for cn in ["V5_Body", "V5_Face", "V5_Connectors"]:
    c = bpy.data.collections.get(cn)
    if not c: continue
    print("==", cn)
    for o in c.all_objects:
        if o.type == 'MESH': print("  %-48s v%7d %s mesh=%s users=%d" % (o.name, len(o.data.vertices), "hidden" if o.hide_get() else "shown", o.data.name, o.data.users))
print("dirty", bpy.data.is_dirty, "libs", [l.filepath for l in bpy.data.libraries])
