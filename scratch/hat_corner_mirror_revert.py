import bpy,json
h=bpy.data.objects['_SC_Rest_Rebuild'];b=bpy.data.objects['hat_BEFORE_CORNER_MIRROR'];h.data=b.data.copy();h.data.update()
print(json.dumps({'restored_pre_mirror_mesh':True}))
