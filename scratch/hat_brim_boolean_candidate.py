import bpy,bmesh,json,time
from pathlib import Path
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
h=bpy.data.objects['_SC_Rest_Rebuild'];brim=bpy.data.objects['_SC_Piece'];before=json.loads(Path(r'G:/Blender/blender-mcp/scratch/hat_brim_boolean_before.json').read_text())
backup=h.copy();backup.data=h.data.copy();backup.name='hat_BEFORE_BRIM_BOOLEAN';bpy.context.collection.objects.link(backup);backup.hide_set(True);backup.hide_render=True
candidate=h.copy();candidate.data=h.data.copy();candidate.name='hat_BRIM_BOOLEAN_CANDIDATE';bpy.context.collection.objects.link(candidate)
mod=candidate.modifiers.new('Seated brim seat cut','BOOLEAN');mod.object=brim;mod.operation='DIFFERENCE';mod.solver='MANIFOLD'
start=time.time();bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(candidate.evaluated_get(bpy.context.evaluated_depsgraph_get()))
candidate.modifiers.clear();candidate.data=me
bm=bmesh.new();bm.from_mesh(me);bad=sum(not e.is_manifold for e in bm.edges);vol=abs(bm.calc_volume())*abs(h.matrix_world.determinant());bm.verts.ensure_lookup_table()
seen=set();components=[]
for v in bm.verts:
 if v.index in seen:continue
 seen.add(v.index);stack=[v];count=0
 while stack:
  x=stack.pop();count+=1
  for edge in x.link_edges:
   y=edge.other_vert(x)
   if y.index not in seen:seen.add(y.index);stack.append(y)
 components.append(count)
bm.free()
removed=before['hat']['volume_mm3']-vol
report={'candidate_vertices':len(me.vertices),'candidate_faces':len(me.polygons),'nonmanifold_edges':bad,'volume_mm3':vol,'removed_mm3':removed,'component_vertex_counts':sorted(components,reverse=True),'elapsed_seconds':time.time()-start,'backup':backup.name,'cuff_cut':False,'saved':False}
valid=bad==0 and removed>.01 and 0.5*before['hat']['volume_mm3']<vol<before['hat']['volume_mm3']
report['valid']=valid
candidate.hide_set(True);candidate.hide_render=True
Path(r'G:/Blender/blender-mcp/scratch/hat_brim_boolean_candidate_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
