"""Uniformly enlarge plush assembly 150%; recut original-size candle pocket."""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
path=Path(bpy.data.filepath)
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
dog=bpy.data.objects['PlushDog'];assert not dog.get('candle_rim_scale'),'Already enlarged'
bpy.ops.wm.save_as_mainfile(filepath=str(path.with_name('SnoopyCandle_V4_pre_150pct_rim.blend')),copy=True)
hat=bpy.data.objects['_SC_Rest']
with bpy.data.libraries.load(str(path.with_name('SnoopyCandle_V4_pre_candle_hat.blend')),link=False) as (a,b): b.objects=['_SC_Rest']
src=b.objects[0];hat.data=src.data.copy();bpy.data.objects.remove(src,do_unlink=True)
names=['PlushDog','PlushNose','PlushEarL','PlushEarR','PlushHat','_SC_Rest','_SC_Piece','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','GlueKey12','GlueKey13']
anchor=Vector((240.71409606933594,0,0));s=1.5
T=Matrix.Translation(anchor)@Matrix.Scale(s,4)@Matrix.Translation(-anchor)
for name in names:
 ob=bpy.data.objects[name]
 mat=ob.matrix_world.copy()
 if name in ['PlushHat','_SC_Rest','_SC_Piece']: mat.translation.z-=80
 ob.matrix_world=T@mat
center=T@Vector((234,8,267-80));cx,cy,z=center
bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=53,depth=300,location=(cx,cy,z+150))
cut=bpy.context.object
m=hat.modifiers.new('106mm candle recess','BOOLEAN');m.object=cut;m.operation='DIFFERENCE';m.solver='MANIFOLD'
bpy.context.view_layer.update();ev=hat.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev);hat.modifiers.clear();hat.data=me
bpy.data.objects.remove(cut,do_unlink=True)
bm=bmesh.new();bm.from_mesh(hat.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();assert bad==0,bad
jar=bpy.data.objects['HatCandleJarPreview'];jar.location=(cx,cy,z+47.5)
hat['candle_seat_radius']=53.;hat['candle_seat_z']=z;hat['candle_mount_center']=[cx,cy];hat['rim_scale']=s;dog['candle_rim_scale']=s
# Verify a full rim comparable to original bowl: solid material 9mm outside pocket,
# 12mm above its flat floor, checked at 720 angular samples.
vs=[hat.matrix_world@v.co for v in hat.data.vertices];bv=BVHTree.FromPolygons(vs,[list(p.vertices) for p in hat.data.polygons])
dist=[]
for i in range(720):
 a=(i+.37)*math.tau/720;direction=Vector((math.cos(a),math.sin(a),0))
 hit,n,idx,d=bv.ray_cast(Vector((cx,cy,z+12)),direction,53.1)
 assert hit and abs(d-53)<.02,('pocket wall missing',i,d)
 # From inside wall material, ray to the outer skin measures remaining rim width.
 hit,n,idx,d=bv.ray_cast(Vector((cx,cy,z+12))+direction*53.05,direction,200)
 assert hit,('outer rim missing',i)
 dist.append(d+.05)
assert min(dist)>9,min(dist)
bpy.ops.object.select_all(action='DESELECT')
for name in names:
 ob=bpy.data.objects[name]
 if not ob.hide_get(): ob.select_set(True)
bpy.context.view_layer.objects.active=hat
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_location=(240.7,0,165);area.spaces.active.region_3d.view_distance=570
bpy.ops.wm.save_as_mainfile(filepath=str(path))
print('Uniform scale',s,'candle floor',list(center),'rim minimum at 12mm high',min(dist),'bad',bad,'dog dimensions',list(dog.dimensions))

