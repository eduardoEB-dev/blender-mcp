import bpy,bmesh,numpy as np,json
from mathutils import Vector
head=bpy.data.objects['PlushDog'];assert bpy.context.mode=='OBJECT';assert not bpy.data.objects.get('head_UNDER_NOSE_BACKUP'),'Local pass already exists'
b=head.copy();b.data=head.data.copy();b.name='head_UNDER_NOSE_BACKUP';bpy.context.scene.collection.objects.link(b);b.hide_set(True);b.hide_render=True
s=np.load(r'G:\Blender\blender-mcp\scratch\under_nose_adjustment.npz');ids=s['ids'];weights={int(i):float(v) for i,v in zip(ids,s['weight'])};original=[v.co.copy() for v in head.data.vertices];inverse=head.matrix_world.inverted().to_3x3()
for i,dy in zip(ids,s['delta_y']):head.data.vertices[int(i)].co=original[int(i)]+inverse@Vector((0,float(dy),0))
bm=bmesh.new();bm.from_mesh(head.data);bm.verts.ensure_lookup_table();bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:
 if any(v.index in weights for v in e.verts):e.smooth=True
bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.to_mesh(head.data);bm.free();head.data.update()
assert all(v.co==original[i] for i,v in enumerate(head.data.vertices) if i not in weights),'Unrelated vertex moved'
normals=[n.vector.copy() for n in head.data.corner_normals];derivatives={int(i):(float(dx),float(dz)) for i,dx,dz in zip(ids,s['dx'],s['dz'])};normal_transform=head.matrix_world.to_3x3().transposed()
for poly in head.data.polygons:
 for loopid in poly.loop_indices:
  vid=head.data.loops[loopid].vertex_index
  if vid not in weights:continue
  dx,dz=derivatives[vid];n=(normal_transform@Vector((dx,-1,dz))).normalized();normals[loopid]=normals[loopid].lerp(n,weights[vid]).normalized()
head.data.normals_split_custom_set(normals);head.data.update()
report={'object':head.name,'vertices_adjusted':len(ids),'vertices_fixed':len(original)-len(ids),'max_displacement_mm':float(np.max(abs(s['delta_y']))),'direction':'front/back only; all X/Z coordinates fixed','groove_below_z_211_4':'unchanged','nose_seat_edge':'unchanged','nonmanifold_edges':bad,'backup':b.name,'nose_position':'unchanged'}
head['under_nose_fix_report']=json.dumps(report);print(json.dumps(report));open(r'G:\Blender\blender-mcp\scratch\under_nose_fix_report.json','w').write(json.dumps(report,indent=2))
