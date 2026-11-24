import bpy,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
o=bpy.data.objects['_SC_Piece'];seat=list(o['seated_loc']);o.location=seat;o.hide_set(False);o.hide_render=False;bpy.context.view_layer.update()
print(json.dumps({'brim_seated_location':list(o.location),'cuts_made':False,'saved':False}))
