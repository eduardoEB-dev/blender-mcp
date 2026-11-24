import bpy,bmesh
D=bpy.data.objects
def trim(a,b):
 m=a.modifiers.new('Clear existing eye fit','BOOLEAN');m.operation='DIFFERENCE';m.solver='MANIFOLD';m.object=b
 try: new=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:a.modifiers.remove(m)
 bm=bmesh.new();bm.from_mesh(new)
 if any(not e.is_manifold or not e.is_contiguous for e in bm.edges):
  bm.free();bpy.data.meshes.remove(new);raise RuntimeError(a.name+' nonmanifold')
 print(a.name,len(bm.verts),round(bm.calc_volume(signed=True),4));bm.free()
 old=a.data;a.data=new
 if not old.users:bpy.data.meshes.remove(old)
head=D['_TMP_Head_V5SmoothEyes']
for side in 'LR':
 a=D[f'_TMP_V5_Eye{side}_SmoothJoin']
 trim(a,D[f'V5_Eye{side}_dome'])
 trim(head,a)
