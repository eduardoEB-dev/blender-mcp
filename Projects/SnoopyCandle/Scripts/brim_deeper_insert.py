"""Transfer marked underside to full-thickness brim; deepen straight insert."""
import bpy,bmesh,json,math,bisect
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree

ROOT=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle')
hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece']
assert not brim.get('deeper_insert_mm'),'Insert already extended'
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for ob in list(bpy.data.objects):
 if ob.name.startswith('_BE_'): bpy.data.objects.remove(ob,do_unlink=True)
backup=Path(bpy.data.filepath).with_name('SnoopyCandle_V4_pre_deeper_brim.blend')
if not backup.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
P=[Vector(p) for p in json.loads((ROOT/'Scripts/brim_extension_picks.json').read_text())]
u=Vector((85.9,33.8,0)).normalized();front=Vector((u.y,-u.x,0))
base=Vector((200.942952,-52.8,0))
D=math.ceil(max(-(p-base).dot(front) for p in P)+3)
CLR=.15
def boolop(ob,cut,op):
 m=ob.modifiers.new('_BrimInsertBoolean','BOOLEAN');m.object=cut;m.operation=op;m.solver='MANIFOLD'
 bpy.context.view_layer.update()
 me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 ob.modifiers.clear();ob.data=me
def worldcopy(src,name):
 ob=bpy.data.objects.new(name,src.data.copy());ob.data.transform(src.matrix_world)
 bpy.context.scene.collection.objects.link(ob);return ob
def stats(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
 bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume();seen=set();sizes=[]
 for v in bm.verts:
  if v.index in seen:continue
  stack=[v];seen.add(v.index);size=0
  while stack:
   q=stack.pop();size+=1
   for e in q.link_edges:
    w=e.other_vert(q)
    if w.index not in seen:seen.add(w.index);stack.append(w)
  sizes.append(size)
 bm.free();return {'bad':bad,'volume':vol,'components':sorted(sizes,reverse=True)}
def bvh(ob):
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])

# Sample the full-thickness straight root in physical millimeters. Its profile
# is ruled along the insertion axis, rather than reduced to a thin tongue.
vs=[brim.matrix_world@v.co for v in brim.data.vertices]
cap=[p for p in vs if abs((p-base).dot(front))<.003]
t0=min((p-base).dot(u) for p in cap);t1=max((p-base).dot(u) for p in cap)
bv=bvh(brim);samples=[]
N=math.ceil((t1-t0)/.25)
for i in range(N+1):
 t=t0+(t1-t0)*i/N
 origin=base+u*t+front*.08
 top=bv.ray_cast(origin+Vector((0,0,310)),Vector((0,0,-1)),100)[0]
 bottom=bv.ray_cast(origin+Vector((0,0,240)),Vector((0,0,1)),100)[0]
 if top and bottom and top.z-bottom.z>.02:
  samples.append([t,top.z+.12,bottom.z-.12])
assert len(samples)>N*.98,(len(samples),N)
# Fair the hidden mating profile so tiny root-triangulation noise does not
# become corrugations along the insert. Its section remains constant in depth.
raw=[r[:] for r in samples]
for i,row in enumerate(samples):
 weights=[(math.exp(-.5*((r[0]-row[0])/1.5)**2),r) for r in raw if abs(r[0]-row[0])<5]
 total=sum(w for w,r in weights)
 for axis in [1,2]:row[axis]=sum(w*r[axis] for w,r in weights)/total
ts=[r[0] for r in samples]
lift=0
for p in P:
 t=(p-base).dot(u);j=max(1,min(len(ts)-1,bisect.bisect_left(ts,t)))
 f=(t-ts[j-1])/(ts[j]-ts[j-1])
 height=samples[j-1][1]*(1-f)+samples[j][1]*f
 lift=max(lift,p.z+.12-height)
for row in samples:row[1]+=lift
def prism(name,clear=0):
 rows=[r[:] for r in samples]
 rows[0][0]-=clear;rows[-1][0]+=clear
 profile=[(r[0],r[1]+clear) for r in rows]+[(r[0],r[2]-clear) for r in reversed(rows)]
 bm=bmesh.new();rings=[]
 for depth in [-D-clear,110]:
  rings.append([bm.verts.new(base+u*t+front*depth+Vector((0,0,z))) for t,z in profile])
 a,b=rings;n=len(a)
 bm.faces.new(a[::-1]);bm.faces.new(b)
 for i in range(n): j=(i+1)%n;bm.faces.new((a[i],a[j],b[j],b[i]))
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
 bmesh.ops.triangulate(bm,faces=bm.faces)
 me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
 assert stats(ob)['bad']==0
 return ob

C=prism('_BE_transfer');Cg=prism('_BE_slot',CLR)
fill=worldcopy(bpy.data.objects['PlushHat'],'_BE_fill');boolop(fill,C,'INTERSECT')
newbrim=worldcopy(brim,'_BE_brim');boolop(newbrim,fill,'UNION')
newhat=worldcopy(hat,'_BE_hat');boolop(newhat,Cg,'DIFFERENCE')
print('depth behind old cut',D,'clearance',CLR,'samples',len(samples))
for ob in [fill,newbrim,newhat]:print(ob.name,stats(ob))
picked=bvh(newbrim)
print('marked point distances to brim',[round(picked.find_nearest(p)[3],5) for p in P])
assert all(picked.find_nearest(p)[3]<.003 for p in P),'Marked patch not fully transferred'
assert stats(newbrim)['bad']==0 and stats(newhat)['bad']==0
# Remove numerical fragments and sub-printable slivers at the mating surface.
def clean_fragments(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();seen=set();components=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);part=[]
  while stack:
   q=stack.pop();part.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);stack.append(w)
  components.append(part)
 components.sort(key=len,reverse=True)
 for part in components[1:]:
  origin=part[0].co
  fs=set(f for v in part for f in v.link_faces);polygons=[list(f.verts) for f in fs]
  volume=abs(sum((f[0].co-origin).dot((f[i].co-origin).cross(f[i+1].co-origin))/6 for f in polygons for i in range(1,len(f)-1)))
  assert volume<.05,('Meaningful detached piece',len(part),volume)
  bmesh.ops.delete(bm,geom=part,context='VERTS')
 bm.to_mesh(ob.data);bm.free()
for ob in [newbrim,newhat]:
 clean_fragments(ob)
 s=stats(ob);assert s['bad']==0 and len(s['components'])==1,s
assert all(bvh(newbrim).find_nearest(p)[3]<.003 for p in P)

# Verify actual brim/hat intersections throughout straight withdrawal.
collisions=[]
for distance in [0,.2,.5,1,3,5,10,15,21,25,35,50,75]:
 trial=worldcopy(newbrim,'_BE_slide_check');trial.location=front*distance
 boolop(trial,newhat,'INTERSECT')
 bm=bmesh.new();bm.from_mesh(trial.data);bm.verts.ensure_lookup_table()
 if bm.verts:bmesh.ops.translate(bm,verts=list(bm.verts),vec=-bm.verts[0].co.copy())
 collision=abs(bm.calc_volume());bm.free();collisions.append(collision)
 bpy.data.objects.remove(trial,do_unlink=True)
assert max(collisions)<.001,('Sliding interference',collisions)

# Confirm deepening the low brim slot leaves the candle floor intact.
cx,cy=hat['candle_mount_center'];zf=hat['candle_seat_z'];roof=bvh(newhat);floor_thickness=[]
for r in [0,10,20,30,40,50,52.9]:
 for i in range(96 if r else 1):
  a=(i+.37)*math.tau/96;p=Vector((cx+r*math.cos(a),cy+r*math.sin(a),zf))
  hit=roof.ray_cast(p+Vector((0,0,.02)),Vector((0,0,-1)),.1)[0]
  assert hit and abs(hit.z-zf)<.002,('Candle floor changed',r,i)
  hit,n,idx,d=roof.ray_cast(p-Vector((0,0,.02)),Vector((0,0,-1)),100)
  assert hit,('Candle floor lost',r,i)
  floor_thickness.append(d+.02)
assert min(floor_thickness)>2,min(floor_thickness)

for src,dst in [(newbrim,brim),(newhat,hat)]:
 src.data.transform(dst.matrix_world.inverted());dst.data=src.data
# Match the original continuous skin normals across the former cut/union.
# Flat hidden slot faces retain their own face normals.
from mathutils.geometry import barycentric_transform
reference=bpy.data.objects['PlushHat'];refme=reference.data;refme.calc_loop_triangles()
reftris=[tuple(t.vertices) for t in refme.loop_triangles]
refverts=[reference.matrix_world@v.co for v in refme.vertices]
skin=BVHTree.FromPolygons(refverts,reftris,all_triangles=True)
refnormalmat=reference.matrix_world.to_3x3().inverted().transposed()
refnormals=[(refnormalmat@v.normal).normalized() for v in refme.vertices]
me=brim.data;me.update();localnormalmat=brim.matrix_world.to_3x3().transposed()
normals=[None]*len(me.loops);matched=0
for poly in me.polygons:
 center=brim.matrix_world@poly.center
 isskin=skin.find_nearest(center)[3]<.003
 poly.use_smooth=isskin
 if isskin:matched+=1
 for li in poly.loop_indices:
  if isskin:
   p=brim.matrix_world@me.vertices[me.loops[li].vertex_index].co
   hit,n,ti,d=skin.find_nearest(p);a,b,c=reftris[ti]
   normal=barycentric_transform(hit,refverts[a],refverts[b],refverts[c],refnormals[a],refnormals[b],refnormals[c]).normalized()
   normals[li]=(localnormalmat@normal).normalized()
  else:normals[li]=poly.normal.copy()
me.normals_split_custom_set(normals)
print('Continuous original skin normals matched on brim faces',matched)
brim['deeper_insert_mm']=D
brim['insertion_direction']=list(-front)
brim['insert_beyond_marked_mm']=D-max(-(p-base).dot(front) for p in P)
hat['brim_slot_clearance_mm']=CLR
for ob in list(bpy.data.objects):
 if ob.name.startswith('_BE_'):bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in [brim,hat]:ob.hide_set(False);ob.hide_render=False;ob.select_set(True)
bpy.context.view_layer.objects.active=brim
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('SAVED: full-thickness brim back extended',D,'mm; extra beyond picks',brim['insert_beyond_marked_mm'],
      'slot clearance',CLR,'min candle floor',min(floor_thickness),
      'max sliding overlap (numerical mm3)',max(collisions),'both parts 1 shell / 0 bad edges')
