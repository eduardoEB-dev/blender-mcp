import bpy,bmesh,json
head=bpy.data.objects['_EYE_POSE_Head'];out=[]
for side in ['L','R']:
 for part in ['black','dome']:
  eye=bpy.data.objects['_EYE_POSE_Eye'+side+'_'+part];mod=head.modifiers.new('Check eye fit','BOOLEAN');mod.operation='INTERSECT';mod.solver='MANIFOLD';mod.object=eye
  me=bpy.data.meshes.new_from_object(head.evaluated_get(bpy.context.evaluated_depsgraph_get()));head.modifiers.remove(mod);bm=bmesh.new();bm.from_mesh(me);vol=abs(bm.calc_volume(signed=True)*head.matrix_world.determinant());out.append({'part':eye.name,'intersection_mm3':vol,'faces':len(me.polygons)});bm.free();bpy.data.meshes.remove(me)
print(json.dumps(out))
