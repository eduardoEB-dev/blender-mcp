import bpy,bmesh
D=bpy.data.objects
def intersect(a,b):
 m=a.modifiers.new('Fit check','BOOLEAN');m.operation='INTERSECT';m.solver='MANIFOLD';m.object=b
 try:
  me=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  bm=bmesh.new();bm.from_mesh(me)
  v=bm.calc_volume()*abs(a.matrix_world.to_3x3().determinant())
  result=(len(bm.faces),round(v,5))
  bm.free();bpy.data.meshes.remove(me);return result
 finally:a.modifiers.remove(m)
for side in 'LR':
 a=D[f'_TMP_V5_Eye{side}_SmoothJoin']
 b=D[f'V5_Eye{side}_dome']
 print(side,'dome',intersect(a,b),'head',intersect(a,D['_TMP_Head_V5SmoothEyes']))
