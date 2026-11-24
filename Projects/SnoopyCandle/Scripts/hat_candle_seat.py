"""Recess original-sized candle holder into hat; preserve outside footprint."""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
assert Path(bpy.data.filepath).name=='SnoopyCandle_V4.blend'
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
hat=bpy.data.objects['_SC_Rest']; original=bpy.data.objects['Bowl']
assert not bpy.data.objects.get('HatCandleHolder'),'Seat already created'
backup=Path(bpy.data.filepath).with_name('SnoopyCandle_V4_pre_candle_hat.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
CX,CY,Z=240.714096,5.0,286.0
basepts=[original.matrix_world@v.co for v in original.data.vertices if abs((original.matrix_world@v.co).z-original.location.z)<.001]
R=max(math.hypot(p.x-original.location.x,p.y-original.location.y) for p in basepts)
def boolean(o,c,operation):
 m=o.modifiers.new('Candle mounting seat','BOOLEAN');m.object=c;m.operation=operation;m.solver='MANIFOLD'
 bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev);o.modifiers.clear();o.data=me
def cylinder(name,r,z0,z1):
 bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=r,depth=z1-z0,location=(CX,CY,(z0+z1)/2))
 o=bpy.context.object;o.name=name;return o
work=bpy.data.objects.new('_HatSeatWork',hat.data.copy());bpy.context.scene.collection.objects.link(work);work.matrix_world=hat.matrix_world.copy()
cut=cylinder('_HatSeatCut',R+.1,Z,360)
boolean(work,cut,'DIFFERENCE');bpy.data.objects.remove(cut,do_unlink=True)
# Same 30 mm keyed dowel as original: 0.2 mm radial clearance, 10.5 mm deep socket.
cut=cylinder('_HatSocket',15.2,Z-10.5,Z+1)
bpy.ops.mesh.primitive_cube_add(size=1,location=(CX,CY-15.2-3.2+(3.2+1)/2,Z-10.5+11.5/2))
key=bpy.context.object;key.dimensions=(6.4,4.2,11.5)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
boolean(cut,key,'UNION');bpy.data.objects.remove(key,do_unlink=True)
boolean(work,cut,'DIFFERENCE');bpy.data.objects.remove(cut,do_unlink=True)
bm=bmesh.new();bm.from_mesh(work.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
assert bad==0 and len(work.data.vertices)>0,bad
hat.data=work.data;bpy.data.objects.remove(work,do_unlink=True)
delta=Vector((CX,CY,Z))-original.location
created=[]
for srcname,dstname,visible in [('Bowl','HatCandleHolder',True),('Paw','HatCandlePaw',True),('Dowel','HatCandleDowel',False),('L_Jar','HatCandleJarPreview',False)]:
 src=bpy.data.objects[srcname];ob=src.copy();ob.data=src.data.copy();ob.name=dstname
 for col in original.users_collection: col.objects.link(ob)
 ob.matrix_world=src.matrix_world.copy();ob.location+=delta
 ob.hide_viewport=False;ob.hide_set(not visible);ob.hide_render=not visible
 created.append(ob)
hat['candle_seat_radius']=R+.1;hat['candle_seat_z']=Z;hat['candle_mount_center']=[CX,CY];hat['dowel_hole']=1
bpy.ops.object.select_all(action='DESELECT');hat.select_set(True)
for ob in created[:2]: ob.select_set(True)
bpy.context.view_layer.objects.active=hat
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_location=(CX,CY,285)
   area.spaces.active.region_3d.view_distance=245
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Seat radius',R+.1,'plane Z',Z,'hat bad edges',bad,'holder same dimensions',list(created[0].dimensions))
