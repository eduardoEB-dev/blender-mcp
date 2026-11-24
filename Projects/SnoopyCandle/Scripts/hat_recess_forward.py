"""Rebuild candle recess 10mm forward, restoring crown outside new footprint."""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

path=Path(bpy.data.filepath)
assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
hat=bpy.data.objects['_SC_Rest']
assert hat.get('rim_scale')==1.5
assert not hat.get('candle_recess_forward_mm'),'Forward shift already applied'
def component_sizes(mesh):
 bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table()
 seen=set();sizes=[]
 for v in bm.verts:
  if v.index in seen: continue
  stack=[v];seen.add(v.index);size=0
  while stack:
   q=stack.pop();size+=1
   for e in q.link_edges:
    w=e.other_vert(q)
    if w.index not in seen: seen.add(w.index);stack.append(w)
  sizes.append(size)
 bm.free();return sorted(sizes,reverse=True)
initial_components=component_sizes(hat.data)
old_center=Vector((*hat['candle_mount_center'],hat['candle_seat_z']))
forward=Vector((33.8,-85.9,0)).normalized()
center=old_center+forward*10
cx,cy,z=center
backup=path.with_name('SnoopyCandle_V4_pre_forward_recess.blend')
if not backup.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)

# Intact pre-candle, post-brim-split hat preserves the repaired left tip and slot.
with bpy.data.libraries.load(str(path.with_name('SnoopyCandle_V4_pre_candle_hat.blend')),link=False) as (a,b):
 b.objects=['_SC_Rest']
source=b.objects[0]
work=bpy.data.objects.new('_HatForwardRecessWork',source.data.copy())
bpy.context.scene.collection.objects.link(work)
work.matrix_world=hat.matrix_world.copy()
bpy.data.objects.remove(source,do_unlink=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=53,depth=300,location=(cx,cy,z+150))
cut=bpy.context.object
m=work.modifiers.new('106mm candle seat shifted toward brim','BOOLEAN')
m.object=cut;m.operation='DIFFERENCE';m.solver='MANIFOLD'
bpy.context.view_layer.update()
ev=work.evaluated_get(bpy.context.evaluated_depsgraph_get())
me=bpy.data.meshes.new_from_object(ev)
work.modifiers.clear();work.data=me
bpy.data.objects.remove(cut,do_unlink=True)

bm=bmesh.new();bm.from_mesh(work.data)
bad=sum(not e.is_manifold for e in bm.edges)
assert bad==0 and len(bm.faces)>0,(bad,len(bm.faces))
bm.verts.ensure_lookup_table()
seen=set();shells=0
for v in bm.verts:
 if v.index in seen: continue
 shells+=1;stack=[v];seen.add(v.index)
 while stack:
  q=stack.pop()
  for e in q.link_edges:
   w=e.other_vert(q)
   if w.index not in seen: seen.add(w.index);stack.append(w)
bm.free()
assert shells==len(initial_components),(shells,initial_components)
assert component_sizes(me)[1:]==initial_components[1:],'Existing brim-slot fragments changed'
vs=[work.matrix_world@v.co for v in me.vertices]
bv=BVHTree.FromPolygons(vs,[list(p.vertices) for p in me.polygons])
widths=[]
for i in range(720):
 a=(i+.37)*math.tau/720;direction=Vector((math.cos(a),math.sin(a),0))
 origin=center+Vector((0,0,12))
 hit,n,idx,d=bv.ray_cast(origin,direction,53.1)
 assert hit and abs(d-53)<.02,('missing inner wall',i,d)
 hit,n,idx,d=bv.ray_cast(origin+direction*53.05,direction,200)
 assert hit,('missing outer rim',i)
 widths.append(d+.05)
assert min(widths)>5.9,min(widths)
# Check the full floor and remaining material under it, including near its edge.
thickness=[]
for r in [0,10,20,30,40,50,52.9]:
 for i in range(96 if r else 1):
  a=(i+.37)*math.tau/96;p=center+Vector((r*math.cos(a),r*math.sin(a),0))
  hit,n,idx,d=bv.ray_cast(p+Vector((0,0,.02)),Vector((0,0,-1)),.1)
  assert hit and abs(hit.z-z)<.002,('floor missing',r,i)
  hit,n,idx,d=bv.ray_cast(p-Vector((0,0,.02)),Vector((0,0,-1)),100)
  assert hit,('floor underside missing',r,i)
  thickness.append(d+.02)
assert min(thickness)>2.5,min(thickness)

hat.data=me
bpy.data.objects.remove(work,do_unlink=True)
hat['candle_mount_center']=[cx,cy]
hat['candle_recess_forward_mm']=10.
hat['candle_recess_forward_direction']=list(forward)
jar=bpy.data.objects['HatCandleJarPreview'];jar.location=(cx,cy,z+47.5)
bpy.ops.object.select_all(action='DESELECT');hat.select_set(True)
bpy.context.view_layer.objects.active=hat
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_location=(cx,cy,285)
   area.spaces.active.region_3d.view_distance=280
bpy.ops.wm.save_as_mainfile(filepath=str(path))
print('Candle center',list(center),'forward shift 10mm; min rim at +12mm',round(min(widths),3),
      'min floor thickness',round(min(thickness),3),'shells',shells,'nonmanifold edges',bad)
