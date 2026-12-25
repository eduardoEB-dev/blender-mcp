import bpy, numpy as np
from mathutils import Matrix
print(bpy.data.filepath)
for o in bpy.data.objects:
    if o.type=='MESH' and o.visible_get(): print(o.name,len(o.data.vertices),[round(x,1) for x in o.matrix_world.translation], [round(x,3) for x in o.matrix_world.to_scale()])
D=bpy.data.objects['PlushDog']; print('dog M',[list(map(lambda x:round(x,4),r)) for r in D.matrix_world])
v=np.load(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work\obj6.npz")['v']
M=np.array(D.matrix_world@Matrix.Scale(0.01,4)); w=v@M[:3,:3].T+M[:3,3]
print('arm ref world min',w.min(0).round(1),'max',w.max(0).round(1))
