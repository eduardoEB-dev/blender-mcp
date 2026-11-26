import bpy,bmesh,numpy as np,json
from mathutils import Vector
h=bpy.data.objects['PlushDog'];assert bpy.context.mode=='OBJECT' and not bpy.data.objects.get('head_CHEEK_BACKUP')
b=h.copy();b.data=h.data.copy();b.name='head_CHEEK_BACKUP';bpy.context.scene.collection.objects.link(b);b.hide_set(True);b.hide_render=True
s=np.load(r'G:\Blender\blender-mcp\scratch\cheek_triangle_adjustment.npz');ids=s['ids'];original=[v.co.copy() for v in h.data.vertices];inverse=h.matrix_world.inverted().to_3x3();n=Vector(s['n']);allowed=set(int(i) for i in ids)
for i,d in zip(ids,s['delta']):h.data.vertices[int(i)].co=original[int(i)]+inverse@(n*float(d))
bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table();bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for e in bm.edges:
 if any(v.index in allowed for v in e.verts):e.smooth=True
for f in bm.faces:
 if any(v.index in allowed for v in f.verts):f.smooth=True
bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.to_mesh(h.data);bm.free();h.data.update()
assert all(v.co==original[i] for i,v in enumerate(h.data.vertices) if i not in allowed),'Unrelated geometry moved'
# Stable normals on the fitted cheek patch; preserve the existing shading elsewhere.
loops=[item.vector.copy() for item in h.data.corner_normals];weights={int(i):float(w) for i,w in zip(ids,s['weight'])};N=h.matrix_world.to_3x3().transposed();target={int(i):(N@Vector(p)).normalized() for i,p in zip(ids,s['normals'])}
for f in h.data.polygons:
 for k in f.loop_indices:
  i=h.data.loops[k].vertex_index
  if i in target:loops[k]=loops[k].lerp(target[i],weights[i]).normalized()
h.data.normals_split_custom_set(loops);h.data.update()
r={'object':h.name,'vertices_adjusted':len(ids),'vertices_fixed':len(original)-len(ids),'max_displacement_mm':float(max(abs(s['delta']))),'nonmanifold_edges':bad,'backup':b.name,'nose_eyes_and_groove':'unchanged'}
h['cheek_triangle_fix_report']=json.dumps(r);open(r'G:\Blender\blender-mcp\scratch\cheek_triangle_report.json','w').write(json.dumps(r,indent=2));print(json.dumps(r))
