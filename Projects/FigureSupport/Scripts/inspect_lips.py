import bpy,json
from mathutils import Vector
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for name in ['support_figurine'] + [o.name for o in bpy.data.collections['Peanuts Bases - Lightweight'].objects]:
    obj = bpy.data.objects[name]
    if name == 'support_figurine':
        print('HOTWHEELS_RAY_HEIGHTS', [(y, obj.ray_cast(Vector((57.5,y,100)),Vector((0,0,-1)))[1].z) for y in (29.2,33.5)])
    points = [obj.matrix_world @ v.co for v in obj.data.vertices]
    print(json.dumps({'name':name,'location':list(obj.location),
        'center_section':sorted(set(tuple(round(c,5) for c in p) for p in points if abs(p.x-(57.5 if name=='support_figurine' else obj.location.x))<45 and p.z>3.61))[:45]}))
