import bpy
for o in sorted(bpy.data.objects,key=lambda o:o.name): print("[",o.name,o.type,len(o.data.polygons) if o.type=="MESH" else "",[round(x,2) for r in o.matrix_world for x in r][3::4],"hide",o.hide_get(),o.hide_viewport,o.hide_render)
