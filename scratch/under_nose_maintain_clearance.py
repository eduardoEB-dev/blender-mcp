import bpy,bmesh,json
h=bpy.data.objects['PlushDog'];c=bpy.data.objects['_FIT_CUT_Nose'];temp=bpy.data.objects.new('_restore_existing_nose_clearance',h.data.copy());bpy.context.scene.collection.objects.link(temp);temp.matrix_world=h.matrix_world.copy();temp.hide_render=True
m=temp.modifiers.new('Maintain existing 0.2 mm seat clearance','BOOLEAN');m.solver='MANIFOLD';m.operation='DIFFERENCE';m.object=c
new=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free();old=temp.data;bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(old);h.data=new
print(json.dumps({'existing_clearance_restored':True,'vertices':len(new.vertices),'nonmanifold':bad,'nose_pose':'unchanged'}))
