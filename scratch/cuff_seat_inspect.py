import bpy,json
print(json.dumps([{'name':o.name,'location':list(o.location),'props':{k:str(o[k]) for k in o.keys()}} for o in [bpy.data.objects['HatCuff'],bpy.data.objects['_SC_Rest_Rebuild']]]))
