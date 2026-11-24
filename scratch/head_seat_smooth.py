import bpy,bmesh,math,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
o=bpy.data.objects['PlushDog']
bpy.context.view_layer.objects.active=o
o.select_set(True)
assert o and o.name=='PlushDog' and o.type=='MESH' and bpy.context.mode=='OBJECT'
assert not bpy.data.objects.get('head_PRE_SEAT_SMOOTH_BACKUP'),'Backup already exists; refusing repeat smoothing'
backup=o.copy();backup.data=o.data.copy();backup.name='head_PRE_SEAT_SMOOTH_BACKUP';bpy.context.scene.collection.objects.link(backup);backup.hide_set(True);backup.hide_render=True
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.normal_update()
n=len(bm.verts);orig=[v.co.copy() for v in bm.verts];world=[o.matrix_world@p for p in orig]
# User now permits movement into eye/nose seats: unlock their jagged head-side edges.
# The separately fitted eye and nose meshes remain untouched for later Boolean recuts.
features=set();sharp=set();zone=set();nose_locked=set();band=set();rim=set()
for e in bm.edges:
 if not e.is_manifold or e.calc_face_angle(0)>math.radians(28):
  sharp.update(v.index for v in e.verts)
mid=242.86794281
width=max(p.x for p in world if p.z>190)-min(p.x for p in world if p.z>190)
for i,p in enumerate(world):
 x,y,z=p
 for cx in (225.279,260.457):
  q=((x-cx)/15.5)**2+((z-245.9)/15.0)**2
  if y<-34 and 224<z<263 and q<2.12:zone.add(i)
 qn=((x-mid)/14.8)**2+((z-223.24)/10.2)**2
 if y<-60 and qn<2.40:zone.add(i)
 # Preserve the center groove below the nose, continuing down to the mouth.
 if abs(x-mid)<=0.04*width and 180<=z<=213.36 and y<-35:band.add(i)
features.update((sharp-zone)|band)
# Audit topology before smoothing; ambiguous shell faces are retained.
nonmanifold=[e for e in bm.edges if not e.is_manifold]
loose_zone_faces=[f for f in bm.faces if any(v.index in zone for v in f.verts) and all(len(e.link_faces)==1 for e in f.edges)]
print('AUDIT',json.dumps({'vertices':n,'sharp_locked':len(sharp),'nose_locked':len(nose_locked),'muzzle_band':len(band),'rim_and_cavity_locked':len(rim),'feature_locked':len(features),'zone':len(zone),'nonmanifold_edges':len(nonmanifold),'isolated_face_candidates':len(loose_zone_faces)}))
# Only disconnected isolated faces demonstrably behind the outer shell qualify.
bvh=BVHTree.FromBMesh(bm);deleted=0
for f in loose_zone_faces:
 c=f.calc_center_median();w=o.matrix_world@c
 origin=o.matrix_world.inverted()@Vector((w.x,-250,w.z));direction=o.matrix_world.inverted().to_3x3()@Vector((0,1,0))
 hit=bvh.ray_cast(origin,direction)
 if hit[0] is not None and hit[2]!=f.index and (o.matrix_world@hit[0]).y<w.y-0.5 and not any(v.index in features for v in f.verts):
  bm.faces.remove(f);deleted+=1
adj=[[] for _ in range(n)]
for e in bm.edges:
 a,b=(v.index for v in e.verts);adj[a].append(b);adj[b].append(a)
mask=np.ones(n,dtype=np.float32)
for i in zone-features:mask[i]=0
for _ in range(3):
 new=mask.copy()
 for i in zone-features:
  if adj[i]:new[i]=0.5*mask[i]+0.5*sum(float(mask[j]) for j in adj[i])/len(adj[i])
 mask=new
for i in features:mask[i]=1
bm.to_mesh(o.data);bm.free();me=o.data
attr=me.attributes.get('.sculpt_mask') or me.attributes.new('.sculpt_mask','FLOAT','POINT');attr.data.foreach_set('value',mask)
assert attr.domain=='POINT' and attr.data_type=='FLOAT'
allowed=set(int(i) for i in np.where(mask<0.999999)[0]);locked=set(range(n))-allowed
method=None
try:
 bpy.ops.object.mode_set(mode='SCULPT')
 area=next((a for a in bpy.context.screen.areas if a.type=='VIEW_3D'),None)
 if area is None:raise RuntimeError('No VIEW_3D context')
 region=next(r for r in area.regions if r.type=='WINDOW')
 with bpy.context.temp_override(area=area,region=region,object=o,active_object=o):
  if not bpy.ops.sculpt.mesh_filter.poll():raise RuntimeError('Mesh filter unavailable')
  for _ in range(5):
   result=bpy.ops.sculpt.mesh_filter(type='SMOOTH',strength=0.12,iteration_count=1)
   if 'FINISHED' not in result:raise RuntimeError(str(result))
 method='Sculpt Mesh Filter Smooth, strength 0.12, 5 repetitions'
except Exception as exc:
 print('FALLBACK',str(exc))
 if o.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
 # Reset any partial filter execution before the single fallback pass.
 p=[v.copy() for v in orig]
 for _ in range(8):
  new=[v.copy() for v in p]
  for i in allowed:
   if adj[i]:
    avg=sum((p[j] for j in adj[i]),Vector())/len(adj[i]);new[i]=p[i]+0.25*(1-float(mask[i]))*(avg-p[i])
  for i in locked:new[i]=orig[i].copy()
  p=new
 for i,v in enumerate(me.vertices):v.co=p[i]
 method='Masked Laplacian, factor 0.25, 8 iterations'
finally:
 if o.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
 for i in locked:me.vertices[i].co=orig[i]
 if me.attributes.get('.sculpt_mask'):me.attributes.remove(me.attributes['.sculpt_mask'])
# Recalculate only normals, preserving coordinates and topology.
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
for f in me.polygons:f.use_smooth=True
me.update()
assert all(me.vertices[i].co==orig[i] for i in locked)
moved=sum(me.vertices[i].co!=orig[i] for i in allowed)
report={'object':o.name,'method':method,'eligible_vertices':len(allowed),'smoothed_vertices':moved,'locked_vertices':len(locked),'feature_locked_vertices':len(features),'locked_max_displacement':0,'deleted_interior_faces':deleted,'mode':o.mode,'mask_removed':me.attributes.get('.sculpt_mask') is None,'backup':backup.name}
o['seat_smoothing_report']=json.dumps(report)
open(r'D:\Blender\blender-mcp\scratch\head_seat_smooth_report.json','w').write(json.dumps(report,indent=2))
print('RESULT',json.dumps(report))
# Save only after visual and coordinate verification.

