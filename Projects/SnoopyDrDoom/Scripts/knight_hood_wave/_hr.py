import bpy,json
json.dump({o.name:o.hide_render for o in bpy.data.objects},open(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/_hr.json','w'))
