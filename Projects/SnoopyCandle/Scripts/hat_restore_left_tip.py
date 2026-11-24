"""Restore original hat left of brim tip; slot cutter extended beyond brim."""
import bpy,bmesh
from pathlib import Path
H=bpy.data.objects['PlushHat']; R=bpy.data.objects['_SC_Rest']; B=bpy.data.objects['_SC_Piece']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
backup=Path(bpy.data.filepath).with_name('SnoopyCandle_V4_pre_left_hat_repair.blend')
if not backup.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
def boolean(ob,cut,op):
 m=ob.modifiers.new('Restore original left hat','BOOLEAN');m.operation=op;m.object=cut;m.solver='MANIFOLD'
 bpy.context.view_layer.update()
 ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=bpy.data.meshes.new_from_object(ev)
 ob.modifiers.clear();ob.data=mesh
patch=bpy.data.objects.new('_hat_original_left_patch',H.data.copy());bpy.context.scene.collection.objects.link(patch);patch.matrix_world=H.matrix_world.copy()
# Entire original left side, stopping before the brim's x=214.14 tip.
bpy.ops.mesh.primitive_cube_add(size=1,location=(157,-5,280))
box=bpy.context.object;box.dimensions=(114,200,140)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
boolean(patch,box,'INTERSECT')
trial=bpy.data.objects.new('_hat_left_repaired',R.data.copy());bpy.context.scene.collection.objects.link(trial);trial.matrix_world=R.matrix_world.copy()
bm=bmesh.new();bm.from_mesh(R.data);oldvol=bm.calc_volume();bm.free()
boolean(trial,patch,'UNION')
bm=bmesh.new();bm.from_mesh(trial.data)
bad=sum(not e.is_manifold for e in bm.edges);newvol=bm.calc_volume();bm.free()
assert bad==0 and len(trial.data.vertices)>0,(bad,len(trial.data.vertices))
R.data=trial.data
for ob in [box,patch,trial]: bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');R.select_set(True);bpy.context.view_layer.objects.active=R
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Restored original left hat: added mm3',round((newvol-oldvol)*abs(R.matrix_world.determinant()),3),'nonmanifold',bad)
