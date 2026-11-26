import bpy;o=bpy.data.objects["_TEMP_HeadPlane"];print(o.type,len(o.data.vertices),o.dimensions[:],tuple(o.matrix_world.translation),[c.name for c in o.users_collection])
