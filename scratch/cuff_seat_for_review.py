import bpy,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
c=bpy.data.objects['HatCuff'];c.location.y=0.;c.hide_set(False);c.hide_render=False
bpy.context.view_layer.update()
print(json.dumps({'cuff_location':list(c.location),'cuts_made':False,'saved':False}))
