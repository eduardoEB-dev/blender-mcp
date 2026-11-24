import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
h=bpy.data.objects['PlushDog'];source=bpy.data.objects['head_CHEEK_BACKUP'];s=np.load(r'D:\Blender\blender-mcp\scratch\cheek_local_patch.npz');bm=bmesh.new();bm.from_mesh(source.data);mark=bm.verts.layers.int.new('cheek_patch_node');
for v in bm.verts:v[mark]=-1
bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();origverts=list(bm.verts);orig={v:v.co.copy() for v in bm.verts};nb=int(s['nb']);bdy=[bm.verts[int(i)] for i in s['loop']];Mi=h.matrix_world.inverted();vo,eo,fo,ids,_,_=delaunay_2d_cdt([Vector(p) for p in s['uv']],[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-9);assert all(len(x)==1 for x in ids)
verts=[]
for item in ids:
 i=item[0];v=bdy[i] if i<nb else bm.verts.new(Mi@Vector(s['world'][i]));v[mark]=i;verts.append(v)
remove=[bm.faces[int(i)] for i in s['faces']];bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY');newfaces=[]
for f in fo:
 if len(f)==3:
  q=bm.faces.new([verts[i] for i in f]);q.smooth=True;newfaces.append(q)
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
loose=[v for v in bm.verts if not v.link_edges]
if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
for e in {e for f in newfaces for e in f.edges}:e.smooth=True
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0
retained=[v for v in origverts if v.is_valid];assert all(v.co==orig[v] for v in retained)
me=bpy.data.meshes.new('PlushDog_smooth_cheek_patch');bm.to_mesh(me);bm.free();h.data=me;me.update()
loops=[item.vector.copy() for item in me.corner_normals];N=h.matrix_world.to_3x3().transposed();attr=me.attributes['cheek_patch_node']
for poly in me.polygons:
 for li in poly.loop_indices:
  index=attr.data[me.loops[li].vertex_index].value
  if index>=0:loops[li]=(N@Vector(s['normals'][index])).normalized()
me.normals_split_custom_set(loops);me.attributes.remove(attr);me.update();r={'object':h.name,'old_faces_replaced':len(remove),'new_patch_faces':len(newfaces),'old_patch_interior_vertices_replaced':len(origverts)-len(retained),'retained_original_vertices_fixed':len(retained),'new_patch_vertices':len(s['uv'])-nb,'new_total_vertices':len(me.vertices),'nonmanifold_edges':bad,'backup':source.name,'nose_eyes_groove':'unchanged'};h['cheek_triangle_fix_report']=json.dumps(r);open(r'D:\Blender\blender-mcp\scratch\cheek_triangle_report.json','w').write(json.dumps(r,indent=2));print(json.dumps(r))
