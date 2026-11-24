import bpy,json
print(json.dumps([{'name':o.name,'location':list(o.location),'dimensions':list(o.dimensions),'hidden':o.hide_get(),'properties':{k:str(o[k]) for k in o.keys() if any(x in k.lower() for x in ['seat','plug','ear','insert','fit'])}} for o in bpy.data.objects if o.type=='MESH' and o.name in ['PlushEarL','PlushEarR','_SC_Piece','_SC_Rest_Rebuild']]))
