import bpy
from mathutils import Vector
for n in ('PlushFootL','PlushFootR'):
    p=bpy.data.objects[n+'_Smooth']; p.matrix_world=bpy.data.objects[n].matrix_world.copy(); p.location+=Vector((0,-130,0))
print('ok')
