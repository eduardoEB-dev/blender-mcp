import bpy,json
d=json.load(open(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/_hr.json'))
ch=[]
for o in bpy.data.objects:
    if o.name in d and o.hide_render!=d[o.name]:o.hide_render=d[o.name];ch.append(o.name)
print('restored',ch,'not in save',[o.name for o in bpy.data.objects if o.name not in d])
