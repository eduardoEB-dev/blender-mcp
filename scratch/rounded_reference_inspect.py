import bpy,numpy as np
from mathutils import Vector
for name in ['PlushDog_Original','PlushDog','EyeL_dome','EyeR_dome']:
 o=bpy.data.objects[name];p=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]);print(name,'vertices',len(p),'bounds',p.min(0),p.max(0),'translation',o.matrix_world.translation[:])
