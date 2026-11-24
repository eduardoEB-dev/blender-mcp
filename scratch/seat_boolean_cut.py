import bpy,bmesh,json,numpy as np,hashlib
from mathutils import Vector
x=bpy.data.objects['PlushDog'];assert len(x.modifiers)==0
# Keep the clean, filled surface available independently of the seat cuts.
base=x.data;base.use_fake_user=True;x['seat_filled_surface_mesh']=base.name
candidate=bpy.data.objects.new('_seat_boolean_candidate',base.copy());bpy.context.scene.collection.objects.link(candidate);candidate.matrix_world=x.matrix_world.copy();candidate.hide_render=True
names=['EyeL_dome','EyeR_dome','EyeL_black','EyeR_black','PlushNose']
states={n:([list(r) for r in bpy.data.objects[n].matrix_world],bpy.data.objects[n].hide_get(),len(bpy.data.objects[n].data.vertices)) for n in names}
results=[]
def cut_with(cutter,label):
 md=candidate.modifiers.new('Temporary seat cut','BOOLEAN');md.solver='MANIFOLD';md.operation='DIFFERENCE';md.object=cutter
 try:new=bpy.data.meshes.new_from_object(candidate.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:candidate.modifiers.remove(md)
 bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free()
 assert bad==0 and vol>0,(label,bad,vol)
 old=candidate.data;candidate.data=new
 if old.users==0:bpy.data.meshes.remove(old)
 results.append([label,len(new.vertices),bad]);print('CUT',results[-1])
for name in names:
 src=bpy.data.objects[name];me=src.data.copy()
 # Use the closed outer nose envelope, avoiding false pegs from its key holes.
 if name=='PlushNose':
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
  # The hull operation retains the original internal geometry unless removed explicitly.
  hull_faces=[f for f in bm.faces]
  bm.to_mesh(me);bm.free()
  # Build a separate hull from the operation's returned geometry only.
  bm=bmesh.new();bm.from_mesh(src.data);res=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
  keep={g for g in res['geom'] if isinstance(g,bmesh.types.BMFace)}
  delete=[f for f in bm.faces if f not in keep]
  if delete:bmesh.ops.delete(bm,geom=delete,context='FACES_ONLY')
  loose=[e for e in bm.edges if not e.link_faces]
  if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
  lone=[v for v in bm.verts if not v.link_edges]
  if lone:bmesh.ops.delete(bm,geom=lone,context='VERTS')
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 cutter=bpy.data.objects.new('_cut_'+name,me);bpy.context.scene.collection.objects.link(cutter);cutter.matrix_world=x.matrix_world.copy()
 try:cut_with(cutter,name)
 finally:bpy.data.objects.remove(cutter,do_unlink=True);bpy.data.meshes.remove(me)
for n in names:
 o=bpy.data.objects[n];assert states[n]==([list(r) for r in o.matrix_world],o.hide_get(),len(o.data.vertices))
# Preserve filled stage and install only the validated result.
new=candidate.data;candidate.data=base;bpy.data.objects.remove(candidate,do_unlink=True);x.data=new
for p in x.data.polygons:p.use_smooth=True
print('Boolean seats completed',json.dumps(results))
x['seat_boolean_report']=json.dumps(results)
