"""Narrow only the hidden insert. The hat mesh is a read-only fitting fixture."""
from pathlib import Path
import hashlib
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle')
helpers=(ROOT/'Scripts/protected_brim_joint.py').read_text()
exec(helpers[:helpers.index('\ndef main():')])

def fingerprint(ob):
 me=ob.data;h=hashlib.sha256()
 for sequence,attr,count,dtype in [(me.vertices,'co',len(me.vertices)*3,np.float32),(me.loops,'vertex_index',len(me.loops),np.int32),(me.polygons,'loop_total',len(me.polygons),np.int32)]:
  data=np.empty(count,dtype=dtype);sequence.foreach_get(attr,data);h.update(data.tobytes())
 return h.hexdigest()

def main_taper():
 if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
 hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece'];original=bpy.data.objects['PlushHat']
 signature=fingerprint(hat);hat_mesh=hat.data;hat_matrix=hat.matrix_world.copy()
 file=Path(bpy.data.filepath);assert file.name=='SnoopyCandle_V4.blend'
 backup=file.with_name('SnoopyCandle_V4_pre_tapered_brim_only.blend')
 if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
 for ob in list(bpy.data.objects):
  if ob.name.startswith('_BT_'):bpy.data.objects.remove(ob,do_unlink=True)

 # Same curved body footprint used to distinguish the visible visor from
 # the concealed insert. Only geometry INSIDE this region may be trimmed.
 mask=body_footprint(original);mask.name='_BT_hidden_region'
 for f in ['brim_protected_left.json','brim_protected_right.json']:
  points=[Vector(p) for p in json.loads((ROOT/'Scripts'/f).read_text())]
  if f=='brim_protected_right.json':
   points += [Vector(p) for p in [(300.8,13,268),(298.3,13,270),(297,22.8,270),(299.2,23,270)]]
  guard=seam_guard(points);guard.name='_BT_guard';boolean(mask,guard,'UNION');bpy.data.objects.remove(guard,do_unlink=True)

 u=Vector((85.9,33.8,0)).normalized();front=Vector((u.y,-u.x,0));base=Vector((200.942952,-52.8,0))
 # Taper is wide at the front/root and narrows gradually toward the rear.
 # At d=30: 126mm wide. At the internal rear d=-3: approximately 80mm.
 V=[]
 for z in [245,285]:
  for depth in [-15,100]:
   for t in [28-.7*depth,112+.7*depth]:V.append(tuple(base+u*t+front*depth+Vector((0,0,z))))
 F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
 wedge=make('_BT_taper_envelope',V,F)
 outside=worldcopy(mask,'_BT_cut_insert_sides');boolean(outside,wedge,'DIFFERENCE')

 # Assemble a temporary copy solely for fit checks; retain the user's
 # pulled-out placement of the actual brim when committing its new mesh.
 before=bpy.data.objects.new('_BT_before',brim.data.copy());before.data.transform(hat_matrix)
 bpy.context.scene.collection.objects.link(before)
 result=worldcopy(before,'_BT_tapered_brim');boolean(result,outside,'DIFFERENCE');keep_main(result)
 s=stats(result);assert s[0]==0 and len(s[1])==1,s
 removed=stats(before)[2]-s[2]
 assert removed>1,('Taper did not narrow insert',removed)
 print('Brim material removed only from insert mm3',removed,'result',s)

 # Subset and visible-surface checks: no addition, no visible bill reshaping.
 check=worldcopy(result,'_BT_added_check');boolean(check,before,'DIFFERENCE')
 assert stats(check)[2]<.01,('Unexpected added material',stats(check))
 newtree=tree(result);masktree=tree(mask);visible_checked=0
 for v in before.data.vertices:
  p=v.co;q,n,idx,d=masktree.find_nearest(p)
  if (p-q).dot(n)>.1:
   visible_checked+=1;assert newtree.find_nearest(p)[3]<.003,('Visible brim changed',tuple(p))
 print('Visible brim vertices preserved',visible_checked)

 collisions=[]
 for distance in [0,.3,1,3,5,10,15,20,30,45,65,90]:
  trial=worldcopy(result,'_BT_fit');trial.location=front*distance
  boolean(trial,hat,'INTERSECT')
  bm=bmesh.new();bm.from_mesh(trial.data);bm.verts.ensure_lookup_table()
  if bm.verts:bmesh.ops.translate(bm,verts=list(bm.verts),vec=-bm.verts[0].co.copy())
  collisions.append(abs(bm.calc_volume()));bm.free();bpy.data.objects.remove(trial,do_unlink=True)
 assert max(collisions)<.01,('Fixed-hat fitting interference',collisions)
 print('Fixed hat slide overlap volumes',collisions)
 assert hat.data==hat_mesh and hat.matrix_world==hat_matrix and fingerprint(hat)==signature,'Hat was changed'

 # Transfer original outside skin normals so the visible bill remains smooth.
 from mathutils.geometry import barycentric_transform
 reference=original.data;reference.calc_loop_triangles()
 triangles=[tuple(t.vertices) for t in reference.loop_triangles]
 vertices=[original.matrix_world@v.co for v in reference.vertices]
 original_tree=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
 normal_matrix=original.matrix_world.to_3x3().inverted().transposed()
 vertex_normals=[(normal_matrix@v.normal).normalized() for v in reference.vertices]
 result.data.transform(hat_matrix.inverted());brim.data=result.data
 me=brim.data;me.update();normals=[None]*len(me.loops);local_normals=hat_matrix.to_3x3().transposed()
 for poly in me.polygons:
  skinface=original_tree.find_nearest(hat_matrix@poly.center)[3]<.003;poly.use_smooth=skinface
  for li in poly.loop_indices:
   if skinface:
    p=hat_matrix@me.vertices[me.loops[li].vertex_index].co
    hit,n,ti,d=original_tree.find_nearest(p);a,b,c=triangles[ti]
    n=barycentric_transform(hit,vertices[a],vertices[b],vertices[c],vertex_normals[a],vertex_normals[b],vertex_normals[c]).normalized()
    normals[li]=(local_normals@n).normalized()
   else:normals[li]=poly.normal.copy()
 me.normals_split_custom_set(normals)
 brim['tapered_insert']=True;brim['fitted_to_unchanged_hat']=True
 brim['taper_half_width_slope']=.7;brim['taper_rear_envelope_width_mm']=79.8
 for ob in list(bpy.data.objects):
  if ob.name.startswith('_BT_'):bpy.data.objects.remove(ob,do_unlink=True)
 assert fingerprint(hat)==signature
 bpy.ops.object.select_all(action='DESELECT');brim.select_set(True);bpy.context.view_layer.objects.active=brim
 bpy.ops.wm.save_as_mainfile(filepath=str(file))
 print('SAVED: ONLY brim insert tapered; hat mesh hash unchanged',signature)

try:main_taper()
except Exception:
 import traceback
 traceback.print_exc(file=sys.stdout)
