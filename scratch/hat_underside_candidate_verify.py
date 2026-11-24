import bpy,bmesh,json
from pathlib import Path
c=bpy.data.objects['hat_ORIGINAL_UNDERSIDE_CANDIDATE'];bm=bmesh.new();bm.from_mesh(c.data);bm.verts.ensure_lookup_table();seen=set();components=[]
for v in bm.verts:
 if v.index in seen:continue
 seen.add(v.index);stack=[v];count=0
 while stack:
  x=stack.pop();count+=1
  for e in x.link_edges:
   y=e.other_vert(x)
   if y.index not in seen:seen.add(y.index);stack.append(y)
 components.append(count)
bm.free()
t=c.copy();bpy.context.scene.collection.objects.link(t);mod=t.modifiers.new('Verify brim clearance preserved','BOOLEAN');mod.object=bpy.data.objects['_SC_Piece'];mod.operation='INTERSECT';mod.solver='EXACT';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);vol=abs(bm.calc_volume())*abs(c.matrix_world.determinant());bm.free();bpy.data.objects.remove(t,do_unlink=True);bpy.data.meshes.remove(me)
report={'component_vertex_counts':sorted(components,reverse=True),'brim_overlap_mm3':vol}
Path(r'D:/Blender/blender-mcp/scratch/hat_underside_candidate_verify.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
