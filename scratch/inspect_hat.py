import bpy, json
print(bpy.data.filepath)
for o in bpy.data.objects:
    if any(k in o.name.lower() for k in ['hat','brim','_sc_']):
        print(o.name, 'hidden',o.hide_get(), 'loc',list(o.location), 'dim',list(o.dimensions),'props',str(dict(o.items()))[:1800])
