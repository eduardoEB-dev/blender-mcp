import bpy,json
from mathutils import Vector
print('file',bpy.data.filepath,'mode',bpy.context.mode)
for name in ['PlushDog','PlushHat','_SC_Rest','_SC_Piece','HatCandleJarPreview']:
 o=bpy.data.objects[name]
 print(name,'matrix',list(map(list,o.matrix_world)),'props',dict(o.items()))
 for i in range(3):
  vals=[(o.matrix_world@v.co)[i] for v in o.data.vertices]
  print(i,min(vals),max(vals))
