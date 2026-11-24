import bpy,json
print(json.dumps({'file':bpy.data.filepath,'active':bpy.context.active_object.name if bpy.context.active_object else None,'mode':bpy.context.mode,'hat':[{'name':o.name,'verts':len(o.data.vertices)} for o in bpy.data.objects if o.type=='MESH' and o.name=='_SC_Rest_Rebuild']}))
