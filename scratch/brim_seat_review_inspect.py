import bpy,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
o=bpy.data.objects['_SC_Piece'];h=bpy.data.objects['_SC_Rest_Rebuild']
print(json.dumps({'brim_location':list(o.location),'hat_location':list(h.location),'properties':{k:str(o[k]) for k in o.keys()}}))
