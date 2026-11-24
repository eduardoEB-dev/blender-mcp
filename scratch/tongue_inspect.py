import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
print('FILE',bpy.data.filepath)
for name in ['PlushDog','PlushTongue']:
 o=bpy.data.objects[name]; a=np.array([o.matrix_world@v.co for v in o.data.vertices]);print(name,len(a),a.min(0),a.max(0),list(o.modifiers))
