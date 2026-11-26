"""Original brim boundary, internally enclosed insert, intact hat side seams."""
import bpy,bmesh,numpy as np,math,json,subprocess,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle')
WORK=ROOT/'Scripts'/'protected_brim_work'
WORK.mkdir(exist_ok=True)
PYTHON=ROOT.parent/'Workflows'/'Seam Cut'/'.venv'/'Scripts'/'python.exe'
CLR=.25

def make(name,V,F):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob
def worldcopy(src,name):
 ob=bpy.data.objects.new(name,src.data.copy());ob.data.transform(src.matrix_world)
 bpy.context.scene.collection.objects.link(ob);return ob
def boolean(ob,cut,op):
 m=ob.modifiers.new('_ProtectedBrim','BOOLEAN');m.object=cut;m.operation=op;m.solver='MANIFOLD'
 bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 ob.modifiers.clear();ob.data=me
def box(name,lo,hi):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(Vector(lo)+Vector(hi))/2)
 ob=bpy.context.object;ob.name=name;ob.dimensions=Vector(hi)-Vector(lo)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return ob
def tree(ob):
 me=ob.data;me.calc_loop_triangles()
 return BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
def signed(tree,p):
 q,n,idx,d=tree.find_nearest(p)
 # A closest triangle's normal gives the wrong sign beyond concave edges.
 # Use actual ray parity so no phantom pocket can form near a distant seam.
 if d<.0003:return 0.
 for values in [(.312543,.481373,.819721),(.731253,.217183,.646193),(.527137,-.773193,.351143)]:
  direction=Vector(values).normalized();origin=p.copy();count=0
  while count<32:
   hit,normal,index,distance=tree.ray_cast(origin,direction,2000)
   if hit is None:return d if count%2 else -d
   count+=1;origin=hit+direction*.002
 raise AssertionError('Invalid solid ray crossings in all directions')
def stats(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();seen=set();components=[]
 bad=sum(not e.is_manifold for e in bm.edges)
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);c=[]
  while st:
   q=st.pop();c.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);st.append(w)
  components.append(c)
 components.sort(key=len,reverse=True)
 result=(bad,[len(c) for c in components],bm.calc_volume());bm.free();return result
def keep_main(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);seen=set();cs=[]
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);c=[]
  while st:
   q=st.pop();c.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);st.append(w)
  cs.append(c)
 cs.sort(key=len,reverse=True)
 for c in cs[1:]:bmesh.ops.delete(bm,geom=c,context='VERTS')
 bm.to_mesh(ob.data);bm.free()
def march(name,field,origin,h):
 a=WORK/(name+'_field.npz');b=WORK/(name+'_mesh.npz')
 np.savez_compressed(a,field=field,origin=np.array(origin),h=h)
 result=subprocess.run([str(PYTHON),str(ROOT/'Scripts/brim_marching_mesh.py'),str(a),str(b)],capture_output=True,text=True,creationflags=0x08000000)
 assert result.returncode==0,result.stderr
 d=np.load(b);print(name,result.stdout.strip());return make('_PJ_'+name,d['V'].tolist(),d['F'].tolist())

def xy_prism(name,ring):
 n=len(ring);V=[(p[0],p[1],z) for z in [250,279.5] for p in ring]
 F=[list(range(n-1,-1,-1)),list(range(n,2*n))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
 ob=make(name,V,F)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
 return ob
def body_footprint(source):
 # The true curved hat-body outline immediately above the visor, projected
 # downward, separates the whole visible bill without a diagonal end cut.
 bm=bmesh.new();bm.from_mesh(source.data);bm.transform(source.matrix_world)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
 cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,279),plane_no=(0,0,1))
 edges=set(e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and all(abs(v.co.z-279)<.001 for v in e.verts))
 seen=set();loops=[]
 for edge in edges:
  if edge in seen:continue
  v=edge.verts[0];start=v;ring=[]
  while True:
   ring.append((v.co.x,v.co.y));available=[e for e in v.link_edges if e in edges and e not in seen]
   if not available:break
   e=available[0];seen.add(e);v=e.other_vert(v)
   if v==start:break
  if len(ring)>3:loops.append(ring)
 def area(r):return sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))/2
 ring=max(loops,key=lambda r:abs(area(r)))
 if area(ring)<0:ring=ring[::-1]
 bm.free();return xy_prism('_PJ_hat_body_footprint',ring)
def seam_guard(points,pad=1.2):
 pts=sorted(set((p.x,p.y) for p in points))
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 lo=[];hi=[]
 for p in pts:
  while len(lo)>1 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
  lo.append(p)
 for p in reversed(pts):
  while len(hi)>1 and cross(hi[-2],hi[-1],p)<=0:hi.pop()
  hi.append(p)
 hull=lo[:-1]+hi[:-1];out=[]
 for i,p in enumerate(hull):
  a=Vector(p)-Vector(hull[i-1]);b=Vector(hull[(i+1)%len(hull)])-Vector(p)
  a.normalize();b.normalize();n0=Vector((a.y,-a.x));n1=Vector((b.y,-b.x));n=(n0+n1).normalized()
  q=Vector(p)+n*min(pad/max(n.dot(n1),.1),pad*2)
  out.append(tuple(q))
 return xy_prism('_PJ_original_seam_guard',out)

def main():
 if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
 hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece'];original=bpy.data.objects['PlushHat']
 file=Path(bpy.data.filepath);assert file.name=='SnoopyCandle_V4.blend'
 backup=file.with_name('SnoopyCandle_V4_pre_internal_brim_joint.blend')
 if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
 for ob in list(bpy.data.objects):
  if ob.name.startswith('_PJ_'):bpy.data.objects.remove(ob,do_unlink=True)
 ref=worldcopy(original,'_PJ_original');original_tree=tree(ref)
 original_brim_transform=brim.matrix_world.copy()
 assembled_transform=hat.matrix_world.copy()

 # Use the actual curved hat-body footprint, never boxes across the visor.
 d=np.load(ROOT/'Scripts/brim_original_loft.npz');anchor=np.array([240.71409606933594,0,0])
 def xform(v):return (np.asarray(v)-anchor-np.array([0,0,80]))*1.5+anchor
 B=make('_PJ_visible_brim',xform(d['brim_V']).tolist(),d['brim_F'].tolist())
 footprint=body_footprint(original);boolean(B,footprint,'DIFFERENCE')
 bpy.data.objects.remove(footprint,do_unlink=True)
 for f in ['brim_protected_left.json','brim_protected_right.json']:
  points=[Vector(p) for p in json.loads((ROOT/'Scripts'/f).read_text())]
  if f=='brim_protected_right.json':
   # Include the rounded lower return of the original right flap. Its thin
   # projecting lip otherwise binds against the brim during withdrawal.
   points += [Vector(p) for p in [(300.8,13,268),(298.3,13,270),(297,22.8,270),(299.2,23,270)]]
  guard=seam_guard(points);boolean(B,guard,'DIFFERENCE');bpy.data.objects.remove(guard,do_unlink=True)
 keep_main(B)
 print('Original visible brim',stats(B))
 protected=[Vector(p) for f in ['brim_protected_left.json','brim_protected_right.json'] for p in json.loads((ROOT/'Scripts'/f).read_text())]
 print('Visible brim minimum seam distance',min(tree(B).find_nearest(p)[3] for p in protected))

 # Sample a smooth full-thickness insertion profile from the original root.
 with bpy.data.libraries.load(str(file.with_name('SnoopyCandle_V4_pre_deeper_brim.blend')),link=False) as (a,b):b.objects=['_SC_Piece']
 src=b.objects[0];src.matrix_world=assembled_transform
 src.data.transform(assembled_transform);src.matrix_world=np.eye(4).tolist();src_tree=tree(src)
 u=Vector((85.9,33.8,0)).normalized();front=Vector((u.y,-u.x,0));base=Vector((200.942952,-52.8,0))
 ts=[];tops=[];bottoms=[]
 for t in np.arange(0,139,.5):
  p=base+u*float(t)+front*.1
  a=src_tree.ray_cast(p+Vector((0,0,310)),Vector((0,0,-1)),100)[0]
  b=src_tree.ray_cast(p+Vector((0,0,240)),Vector((0,0,1)),100)[0]
  if a and b:ts.append(t);tops.append(a.z);bottoms.append(b.z)
 bpy.data.objects.remove(src,do_unlink=True)
 # Core is 3mm inside the original outer skin and short of both side ends.
 # It closes the crescent internally but never reaches the hat's side seams.
 visible_tree=tree(B)
 # Grid axes are lateral t / outward drawing depth / height. A visibility
 # constraint admits an internal point only when its first exit from the
 # original solid is through the actual brim, never through a hat wall.
 h=.5;origin=np.array([6.,-4.,262.5]);end=np.array([133.,65.,279.])
 axes=[np.arange(origin[i],end[i]+h*.5,h) for i in range(3)]
 # Project every original non-brim outer face into the drawing cross-section.
 # Erode that opening before making the insert, so its entire travel path
 # remains clear of the original hat exterior (including underside folds).
 ref.data.calc_loop_triangles()
 rv=[v.co.copy() for v in ref.data.vertices]
 protected_faces=[]
 for triangle in ref.data.loop_triangles:
  indices=tuple(triangle.vertices);center=sum((rv[i] for i in indices),Vector())/3
  if visible_tree.find_nearest(center)[3]>.003:protected_faces.append(indices)
 wall_tree=BVHTree.FromPolygons(rv,protected_faces,all_triangles=True)
 safe=np.empty((len(axes[0]),len(axes[2])),bool)
 for ix,t in enumerate(axes[0]):
  for iz,z in enumerate(axes[2]):
   p=base+u*float(t)+front*(-4)+Vector((0,0,z))
   safe[ix,iz]=wall_tree.ray_cast(p,front,200)[0] is None
 af=WORK/'aperture_input.npz';ao=WORK/'aperture_phi.npz'
 np.savez_compressed(af,safe=safe,h=h)
 result=subprocess.run([str(PYTHON),str(ROOT/'Scripts/brim_aperture_field.py'),str(af),str(ao)],capture_output=True,text=True,creationflags=0x08000000)
 assert result.returncode==0,result.stderr
 aperture=np.load(ao)['phi']-1.0
 print('Safe drawing aperture cells',int(np.sum(aperture>0)))
 field=np.empty(tuple(len(a) for a in axes),np.float32)
 for ix,t in enumerate(axes[0]):
  for iy,depth in enumerate(axes[1]):
   xy=base+u*float(t)+front*float(depth)
   top=float(np.interp(t,ts,tops))-.45;bottom=float(np.interp(t,ts,bottoms))+.45
   lateral=min(t-7,132-t,depth+3)
   for iz,z in enumerate(axes[2]):
    limit=min(lateral,top-z,z-bottom,aperture[ix,iz])
    value=min(limit,signed(original_tree,Vector((xy.x,xy.y,z)))-3) if limit>-.6 else limit
    field[ix,iy,iz]=value
 core=march('internal_core',field,origin,h)
 def to_world(ob):
  for v in ob.data.vertices:
   t,depth,z=v.co;v.co=base+u*t+front*depth+Vector((0,0,z))
  # The t/depth basis is left handed; restore outward face winding.
  bm=bmesh.new();bm.from_mesh(ob.data)
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.to_mesh(ob.data);bm.free();ob.data.update()
 to_world(core);keep_main(core)
 print('Internal core',stats(core),'skin distance min',min(original_tree.find_nearest(v.co)[3] for v in core.data.vertices))
 sweep_field=np.maximum.accumulate(field,axis=1)+CLR
 sweep=march('internal_slide_channel',sweep_field,origin,h);to_world(sweep);keep_main(sweep)
 boolean(B,core,'UNION');keep_main(B)
 assert stats(B)[0]==0 and len(stats(B)[1])==1,stats(B)
 print('Brim including protected internal insert',stats(B))

 # Offset only the finished insert to create its fitting pocket.
 bv=tree(B);coords=np.array([list(v.co) for v in B.data.vertices]);h=.45
 origin=coords.min(0)-1.2;end=coords.max(0)+1.2
 axes=[np.arange(origin[i],end[i]+h*.5,h) for i in range(3)]
 field=np.empty(tuple(len(a) for a in axes),np.float32)
 for ix,x in enumerate(axes[0]):
  for iy,y in enumerate(axes[1]):
   for iz,z in enumerate(axes[2]):field[ix,iy,iz]=signed(bv,Vector((x,y,z)))+CLR
 pocket=march('fitting_pocket',field,origin,h)
 boolean(pocket,sweep,'UNION')
 # The full original hat is restored before the two deliberate recesses.
 H=worldcopy(original,'_PJ_repaired_hat')
 cx,cy=hat['candle_mount_center'];zf=hat['candle_seat_z']
 bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=53,depth=300,location=(cx,cy,zf+150))
 cut=bpy.context.object;cut.name='_PJ_candle';boolean(H,cut,'DIFFERENCE');bpy.data.objects.remove(cut,do_unlink=True)
 boolean(H,pocket,'DIFFERENCE');keep_main(H)
 assert stats(H)[0]==0 and len(stats(H)[1])==1,stats(H)
 ht=tree(H)
 assert all((p-ht.find_nearest(p)[0]).dot(ht.find_nearest(p)[1])<.003 for p in protected),'Protected seam not restored'
 skin_points=[p for p in protected if original_tree.find_nearest(p)[3]<.003]
 assert all(ht.find_nearest(p)[3]<.003 for p in skin_points),'Original side skin changed'
 assert all(tree(B).find_nearest(p)[3]>.5 for p in protected),'Brim still reaches a marked seam'
 print('Protected seam points',len(protected),'original surface points',len(skin_points),'all restored')
 # Verify the whole exterior below the candle floor, not only picked points.
 # Only the actual visible brim and its narrow glue clearance may change owner.
 checked=0;changed=[]
 for v in ref.data.vertices:
  p=v.co
  if p.z>=zf-.5 or visible_tree.find_nearest(p)[3]<.75:continue
  checked+=1;distance=ht.find_nearest(p)[3]
  if distance>.01:changed.append((list(p),distance))
 print('Original exterior vertices checked',checked,'changed away from brim',len(changed))
 assert not changed,('Unexpected outer hat cut',changed[:8])

 # Test straight withdrawal without cutting a path through any protected side.
 collisions=[]
 for distance in [0,.3,1,3,5,10,15,20,30,45,65,90]:
  trial=worldcopy(B,'_PJ_slide');trial.location=front*distance;boolean(trial,H,'INTERSECT')
  bm=bmesh.new();bm.from_mesh(trial.data);bm.verts.ensure_lookup_table()
  if bm.verts:bmesh.ops.translate(bm,verts=list(bm.verts),vec=-bm.verts[0].co.copy())
  volume=abs(bm.calc_volume());bm.free();collisions.append(volume)
  bpy.data.objects.remove(trial,do_unlink=True)
 print('Slide overlap volumes',collisions)
 assert max(collisions)<.01,('Slide interference',collisions)
 # Validate candle's flat floor after the new enclosed pocket.
 floor=[]
 for r in [0,15,30,45,52.9]:
  for i in range(96 if r else 1):
   a=(i+.37)*math.tau/96;p=Vector((cx+r*math.cos(a),cy+r*math.sin(a),zf))
   hit=ht.ray_cast(p+Vector((0,0,.02)),Vector((0,0,-1)),.1)[0]
   assert hit and abs(hit.z-zf)<.003,('Candle floor changed',r,i)
   hit,n,idx,d=ht.ray_cast(p-Vector((0,0,.02)),Vector((0,0,-1)),100)
   assert hit,('Candle floor lost',r,i)
   floor.append(d+.02)
 assert min(floor)>2,min(floor)
 print('Candle minimum floor',min(floor))

 # Keep everything provisional until all geometric checks above pass.
 B.data.transform(assembled_transform.inverted());brim.data=B.data
 H.data.transform(assembled_transform.inverted());hat.data=H.data
 # Preserve continuous original shading on the visible brim surface.
 from mathutils.geometry import barycentric_transform
 reference=original.data;reference.calc_loop_triangles()
 triangles=[tuple(t.vertices) for t in reference.loop_triangles]
 vertices=[original.matrix_world@v.co for v in reference.vertices]
 normmat=original.matrix_world.to_3x3().inverted().transposed()
 vertexnormals=[(normmat@v.normal).normalized() for v in reference.vertices]
 localnorm=assembled_transform.to_3x3().transposed();me=brim.data;me.update()
 normals=[None]*len(me.loops)
 for poly in me.polygons:
  skinface=original_tree.find_nearest(assembled_transform@poly.center)[3]<.003
  poly.use_smooth=skinface
  for li in poly.loop_indices:
   if skinface:
    p=assembled_transform@me.vertices[me.loops[li].vertex_index].co
    hit,n,ti,d=original_tree.find_nearest(p);a,b,c=triangles[ti]
    n=barycentric_transform(hit,vertices[a],vertices[b],vertices[c],vertexnormals[a],vertexnormals[b],vertexnormals[c]).normalized()
    normals[li]=(localnorm@n).normalized()
   else:normals[li]=poly.normal.copy()
 me.normals_split_custom_set(normals)
 for key in ['deeper_insert_mm','whole_lower_brim','rear_right_hat_limit_y','insert_beyond_marked_mm']:
  if key in brim:del brim[key]
 brim['protected_internal_insert']=True;brim['insertion_direction']=list(-front)
 hat['protected_side_seams']=True;hat['brim_slot_clearance_mm']=CLR
 brim.matrix_world=original_brim_transform
 for ob in list(bpy.data.objects):
  if ob.name.startswith('_PJ_'):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.object.select_all(action='DESELECT');hat.select_set(True);bpy.context.view_layer.objects.active=hat
 bpy.ops.wm.save_as_mainfile(filepath=str(file))
 print('SAVED: original exterior restored; internally enclosed brim insert; both meshes closed.')

try:
 main()
except Exception:
 import traceback
 traceback.print_exc(file=sys.stdout)
