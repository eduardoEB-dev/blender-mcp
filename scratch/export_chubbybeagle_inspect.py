import bpy
print(bpy.data.filepath)
for o in bpy.context.scene.objects:
 if o.type=='MESH':print(o.name,len(o.data.vertices),'hidden',o.hide_get(),o.hide_render,'collections',[c.name for c in o.users_collection])
