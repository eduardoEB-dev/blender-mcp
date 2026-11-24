import bpy,bmesh,numpy as np,json
from mathutils import Matrix,Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')

for old in list(bpy.data.objects):
 if old.name.startswith(('_EYE_POSE_','_EYE_NEW_SEAT_')):
  me=old.data;bpy.data.objects.remove(old,do_unlink=True)
  if me.users==0:bpy.data.meshes.remove(me)
head=bpy.data.objects['PlushDog'];H=head.matrix_world.copy();Mi=H.inverted();D=np.load('D:/Blender/blender-mcp/scratch/eye_pose_target.npz')
for side in ['L','R']:
 T=Matrix(D[side].tolist())
 for part in ['black','dome']:
  src=bpy.data.objects['Eye'+side+'_'+part];o=src.copy();o.data=src.data.copy();o.name='_EYE_POSE_'+src.name;bpy.context.collection.objects.link(o);o.matrix_world=T@src.matrix_world;o.hide_set(True);o.hide_render=True
candidate=bpy.data.objects.new('_EYE_POSE_Head',head.data.copy());bpy.context.collection.objects.link(candidate);candidate.matrix_world=H;candidate.hide_set(True);candidate.hide_render=True

def boolean(target,tool,operation):
 mod=target.modifiers.new('Eye contour fit','BOOLEAN');mod.solver='EXACT' if operation=='UNION' else 'MANIFOLD';mod.operation=operation;mod.object=tool
 try:mesh=bpy.data.meshes.new_from_object(target.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:target.modifiers.remove(mod)
 bm=bmesh.new();bm.from_mesh(mesh);bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free();assert bad==0 and vol>0,(operation,tool.name,bad,vol)
 old=target.data;target.data=mesh
 if old.users==0:bpy.data.meshes.remove(old)
 print(operation,tool.name,len(mesh.vertices))

def duplicate(source,name):
 o=bpy.data.objects.new(name,source.data.copy());bpy.context.collection.objects.link(o);o.matrix_world=source.matrix_world.copy();o.hide_set(True);o.hide_render=True;return o
# Restore only each old socket region from the original smooth head surface.
# Expanded envelopes overlap the surrounding unchanged skin; all other head work is retained.
for side in ['L','R']:
 src=bpy.data.objects['_FIT_CUT_Eye'+side];region=duplicate(src,'_EYE_RESTORE_REGION_'+side)
 # Clearance-sized overlap at the seat boundary, avoiding changes beyond the immediate eye collar.
 center=sum((v.co for v in region.data.vertices),Vector())/len(region.data.vertices)
 for v in region.data.vertices:
  d=v.co-center
  if d.length:v.co+=d.normalized()*(.65/347.499176)
 fill=duplicate(bpy.data.objects['head_PRE_GLUE_CLEARANCE_BACKUP'],'_EYE_RESTORE_FILL_'+side);fill.matrix_world=H
 boolean(fill,region,'INTERSECT');boolean(candidate,fill,'UNION')
 for o in [region,fill]:
  me=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if me.users==0:bpy.data.meshes.remove(me)
# Cut shallow seats for the revised, rigid eye assemblies, retaining the existing 0.2 mm clearance.
for side in ['L','R']:
 src=bpy.data.objects['_FIT_CUT_Eye'+side];cut=duplicate(src,'_EYE_NEW_SEAT_'+side);cut.matrix_world=Matrix(D[side].tolist())@src.matrix_world
 boolean(candidate,cut,'DIFFERENCE')
# Restore the original nose and nose-key cuts wherever the eye fill might overlap them.
# Nose and nose keys lie outside the restored eye surface; retain their existing cuts.
for f in candidate.data.polygons:f.use_smooth=True
print('STAGED_ONLY')
