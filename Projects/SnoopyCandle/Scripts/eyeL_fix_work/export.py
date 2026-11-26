import bpy,numpy as np,os,json
from mathutils import Vector
W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
for name in ['EyeL_black','EyeL_dome','PlushDog']:
 o=bpy.data.objects[name]; o.data.calc_loop_triangles()
 np.savez(W+'/'+name+'.npz',v=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]),f=np.array([t.vertices[:] for t in o.data.loop_triangles]))
print('exported')
