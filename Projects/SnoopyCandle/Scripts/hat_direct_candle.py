"""Hat itself holds the candle; restore crown and cut candle-sized flat seat."""
import bpy,bmesh
from pathlib import Path
from mathutils import Vector
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
path=Path(bpy.data.filepath)
assert path.name=='SnoopyCandle_V4.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(path.with_name('SnoopyCandle_V4_pre_direct_hat_candle.blend')),copy=True)
hat=bpy.data.objects['_SC_Rest']
with bpy.data.libraries.load(str(path.with_name('SnoopyCandle_V4_pre_candle_hat.blend')),link=False) as (src,dst):
 dst.objects=['_SC_Rest']
source=dst.objects[0]
hat.data=source.data.copy()
bpy.data.objects.remove(source,do_unlink=True)
for name in ['HatCandleHolder','HatCandlePaw','HatCandleDowel','HatCandleJarPreview']:
 ob=bpy.data.objects.get(name)
 if ob: bpy.data.objects.remove(ob,do_unlink=True)
for key in ['candle_seat_radius','candle_seat_z','candle_mount_center','dowel_hole']:
 if key in hat: del hat[key]
CX,CY,Z,R=234.0,5.0,274.0,53.0
bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=R,depth=360-Z,location=(CX,CY,(360+Z)/2))
cut=bpy.context.object
m=hat.modifiers.new('Direct candle recess diameter 106','BOOLEAN');m.object=cut;m.operation='DIFFERENCE';m.solver='MANIFOLD'
bpy.context.view_layer.update();ev=hat.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=bpy.data.meshes.new_from_object(ev)
hat.modifiers.clear();hat.data=mesh;bpy.data.objects.remove(cut,do_unlink=True)
bm=bmesh.new();bm.from_mesh(hat.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
assert bad==0,bad
jar=bpy.data.objects['L_Jar'].copy();jar.data=jar.data.copy();jar.name='HatCandleJarPreview'
bpy.context.scene.collection.objects.link(jar)
jar.location=Vector((CX,CY,Z+47.5));jar.hide_viewport=False;jar.hide_set(True);jar.hide_render=True
hat['candle_seat_radius']=R;hat['candle_seat_z']=Z;hat['candle_mount_center']=[CX,CY]
bpy.ops.object.select_all(action='DESELECT');hat.select_set(True);bpy.context.view_layer.objects.active=hat
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_location=(CX,CY,275);area.spaces.active.region_3d.view_distance=185
bpy.ops.wm.save_as_mainfile(filepath=str(path))
print('Hat directly holds candle: diameter 106 recess, flat floor Z274; original crown restored outside recess; no dowel socket; bad edges',bad)
