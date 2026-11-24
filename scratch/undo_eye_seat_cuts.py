import bpy,bmesh,json
x=bpy.data.objects['PlushDog'];assert bpy.context.mode=='OBJECT'
assert x.get('seat_filled_surface_mesh') in bpy.data.meshes
old=x.data;old.use_fake_user=True;x['discarded_eye_cut_trial_mesh']=old.name
base=bpy.data.meshes[x['seat_filled_surface_mesh']]
candidate=bpy.data.objects.new('_undo_eye_cuts_candidate',base.copy());bpy.context.scene.collection.objects.link(candidate);candidate.matrix_world=x.matrix_world.copy();candidate.hide_render=True
# Repeat only the existing nose cut on the exact pre-cut filled surface.
# This removes eye cuts without accumulating any smoothing.
src=bpy.data.objects['PlushNose'];me=src.data.copy();bm=bmesh.new();bm.from_mesh(src.data)
r=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
keep={g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)}
delete=[f for f in bm.faces if f not in keep]
if delete:bmesh.ops.delete(bm,geom=delete,context='FACES_ONLY')
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
lone=[v for v in bm.verts if not v.link_edges]
if lone:bmesh.ops.delete(bm,geom=lone,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
cutter=bpy.data.objects.new('_restore_nose_cut_only',me);bpy.context.scene.collection.objects.link(cutter);cutter.matrix_world=x.matrix_world.copy()
try:
 md=candidate.modifiers.new('Temporary restore nose seat','BOOLEAN');md.solver='MANIFOLD';md.operation='DIFFERENCE';md.object=cutter
 try:new=bpy.data.meshes.new_from_object(candidate.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:candidate.modifiers.remove(md)
 bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free()
 x.data=new
 for p in new.polygons:p.use_smooth=True
finally:
 tmp=candidate.data;bpy.data.objects.remove(candidate,do_unlink=True)
 if tmp.users==0:bpy.data.meshes.remove(tmp)
 bpy.data.objects.remove(cutter,do_unlink=True);bpy.data.meshes.remove(me)
x['seat_boolean_report']=json.dumps({'eye_cuts':'undone at user request','nose_cut':'retained','additional_smoothing':False})
x.select_set(True);bpy.context.view_layer.objects.active=x
print(json.dumps({'eye_cuts':'undone','eye_areas':'exact original smooth filled patch restored','nose_cut':'retained','vertices':len(new.vertices),'nonmanifold':bad,'modifiers':len(x.modifiers),'mode':x.mode}))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
