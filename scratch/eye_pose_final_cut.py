import bpy,bmesh,json
head=bpy.data.objects['_EYE_POSE_Head'];out=[]
for side in ['L','R']:
 cut=bpy.data.objects['_EYE_NEW_SEAT_'+side];mod=head.modifiers.new('Shallow eye clearance seat','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='MANIFOLD';mod.object=cut
 me=bpy.data.meshes.new_from_object(head.evaluated_get(bpy.context.evaluated_depsgraph_get()));head.modifiers.remove(mod);old=head.data;head.data=me
 if old.users==0:bpy.data.meshes.remove(old)
bm=bmesh.new();bm.from_mesh(head.data);bm.normal_update()
for e in bm.edges:
 p=head.matrix_world@((e.verts[0].co+e.verts[1].co)/2)
 if 202<p.x<284 and 227<p.z<264.5 and p.y<-27 and e.is_manifold:e.smooth=e.calc_face_angle(0)<.6
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));print(json.dumps({'vertices':len(bm.verts),'nonmanifold':sum(not e.is_manifold for e in bm.edges),'zero_faces':sum(f.calc_area()<1e-18 for f in bm.faces)}));assert not any(not e.is_manifold for e in bm.edges);bm.to_mesh(head.data);bm.free();head.data.update()
